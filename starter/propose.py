import json
import shutil
from pathlib import Path

# Cho sẵn trong harness/proposals.py: schema Proposal, bộ đọc JSON nghiêm ngặt và
# hàm ghi diff cùng metadata. Nên đọc trước khi viết hai hàm bên dưới.
from harness.proposals import Proposal, parse_proposal, write_candidate_record


def build_reflection_prompt(clusters: list[dict], config_dir: Path, max_cards: int = 3) -> list[dict]:
    """Nhận các cụm dev và snapshot v0, trả messages chứa role và content.

    Message cuối có content là chuỗi JSON với 3 khóa split ("dev"), cards và
    config. Card lấy từ các cụm đầu danh sách theo đúng thứ tự nhận vào, tối
    đa min(3, max_cards) và không âm. Mỗi card có key, count (len task_ids) và
    events tóm tắt từ dev (chỉ giữ suite, passed, attempt, failed_tags).
    config ánh xạ đường dẫn tương đối (system_prompt.md, skills/*.md,
    memory.jsonl) sang nội dung của snapshot. Không gửi nội dung test hoặc
    metadata riêng của evaluator. Từ chối cụm ngoài dev
    bằng ValueError. Ví dụ 5 cụm dev với max_cards=9 cho tối đa 3 card.

    Xem docs/GUIDE.md § CP3, docs/CONTRACTS.md § Proposer.
    """
    for cluster in clusters:
        if not isinstance(cluster, dict) or cluster.get("split") != "dev":
            raise ValueError("Chỉ nhận cụm dev")
        if any(item.get("split") != "dev" for item in cluster.get("evidence", [])):
            raise ValueError("Evidence phải thuộc dev")
    limit = max(0, min(3, max_cards))
    cards = []
    for cluster in clusters[:limit]:
        events = []
        for item in cluster.get("evidence", []):
            event = item.get("event", {})
            events.append({"suite": event.get("suite"), "passed": event.get("passed"),
                           "attempt": event.get("attempt"), "failed_tags": event.get("failed_tags", [])})
        cards.append({"key": cluster["key"], "count": len(cluster.get("task_ids", [])), "events": events})
    base_dir = Path(config_dir)
    config = {}
    for rel in ["system_prompt.md", *sorted(p.relative_to(base_dir).as_posix()
                                            for p in (base_dir / "skills").glob("*.md")), "memory.jsonl"]:
        path = base_dir / rel
        if path.is_file():
            config[rel] = path.read_text(encoding="utf-8")
    return [
        {"role": "system", "content": "You improve a bugfix agent by proposing exactly one change to its "
                                      "prompt, skills or memory. Reply with one JSON Proposal object."},
        {"role": "user", "content": json.dumps({"split": "dev", "cards": cards, "config": config},
                                                ensure_ascii=False, sort_keys=True)},
    ]


def make_candidate(proposal: Proposal, base_dir: Path, out_dir: Path) -> Path:
    """Áp Proposal lên bản sao snapshot base_dir và trả đường dẫn out_dir.

    Tạo đúng 1 thay đổi cấu hình, rồi gọi write_candidate_record(out_dir,
    proposal, before, after) với nội dung trước và sau của target_file để ghi
    diff cạnh out_dir và results/candidate.json. edit_prompt và add_skill thay
    hoặc tạo cả tệp, add_memory nối vào cuối memory.jsonl. Không sửa
    state.json: checksum memory do bước release tính lại, sửa ở đây sẽ thành
    tệp đổi thứ hai và bị guard từ chối. Giữ nguyên các tệp khác. Từ chối ghi đè thư mục
    ứng viên, skill trùng và thay đổi rỗng bằng ValueError. Lỗi đọc hoặc ghi
    có thể gây OSError. Ví dụ nối 3 dòng memory chỉ đổi 1 tệp và sinh 1 diff.

    Xem docs/GUIDE.md § CP3, docs/CONTRACTS.md § Proposer.
    """
    base_dir, out_dir = Path(base_dir), Path(out_dir)
    if out_dir.exists():
        raise ValueError("Thư mục ứng viên đã tồn tại")
    target = proposal.target_file
    before_path = base_dir / target
    if proposal.change_type == "add_skill" and before_path.exists():
        raise ValueError("Skill đã tồn tại")
    before = before_path.read_text(encoding="utf-8") if before_path.is_file() else ""
    if proposal.change_type == "add_memory":
        lines = proposal.content.strip().splitlines()
        after = before + ("" if not before or before.endswith("\n") else "\n") + "\n".join(lines) + "\n"
    else:
        after = proposal.content
    if after == before:
        raise ValueError("Thay đổi rỗng")
    shutil.copytree(base_dir, out_dir)
    dest = out_dir / target
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(after, encoding="utf-8")
    write_candidate_record(out_dir, proposal, before, after)
    return out_dir
