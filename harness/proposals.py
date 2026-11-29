"""Provided proposal schema, candidate record, and offline idea file."""
import difflib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from .contracts import atomic_text, canonical, finite_number, read_json, write_json

PLACEHOLDER = "_(điền)_"
IDEA_FIELDS = {"target_cluster", "hypothesis", "lesson", "evidence_task_ids",
               "predicted_delta_pp", "predicted_token_change_pct"}


@dataclass
class Proposal:
    change_type: str
    target_file: str
    content: str
    target_cluster: str
    hypothesis: str
    predicted_delta_pp: float
    predicted_token_change_pct: float


def _unique(pairs):
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("JSON đề xuất có khóa trùng")
    return value


def parse_proposal(text: str) -> Proposal:
    """Parse exactly one JSON object with the Proposal fields; reject anything else."""
    data = json.loads(text, object_pairs_hook=_unique)
    if not isinstance(data, dict) or set(data) != set(Proposal.__dataclass_fields__):
        raise ValueError("Schema đề xuất không hợp lệ")
    textual = ("change_type", "target_file", "content", "target_cluster", "hypothesis")
    if any(not isinstance(data[key], str) or not data[key].strip() for key in textual):
        raise ValueError("Đề xuất thiếu nội dung")
    if any(not finite_number(data[key]) for key in ("predicted_delta_pp", "predicted_token_change_pct")):
        raise ValueError("Dự đoán phải là số hữu hạn")
    kind, target = data["change_type"], data["target_file"]
    choices = {"edit_prompt": target == "system_prompt.md", "add_memory": target == "memory.jsonl",
               "add_skill": bool(re.fullmatch(r"skills/[\w-]+\.md", target))}
    if not choices.get(kind):
        raise ValueError("Đường dẫn đề xuất ngoài bề mặt")
    if kind == "add_memory":
        lines = data["content"].strip().splitlines()
        if len(lines) > 5 or any(not isinstance(json.loads(line), dict) for line in lines):
            raise ValueError("Memory cần từ 1 đến 5 đối tượng JSON")
    return Proposal(**data)


def write_candidate_record(out_dir: Path, proposal: Proposal, before: str, after: str) -> None:
    """Write <out_dir>.diff and results/candidate.json next to the candidates directory."""
    out_dir = Path(out_dir)
    diff = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                        "a/" + proposal.target_file, "b/" + proposal.target_file))
    atomic_text(out_dir.with_suffix(".diff"), diff)
    write_json(out_dir.parent.parent / "results/candidate.json",
               {**asdict(proposal), "used_example": False, "edited_by_human": False})


def load_idea(path: Path, clusters: list[dict]) -> dict:
    """Validate the learner's offline idea file against the dev clusters."""
    path = Path(path)
    if not path.is_file():
        raise ValueError("Thiếu submission/idea.json. Chạy init-report rồi điền theo GUIDE § CP3")
    data = read_json(path)
    if not isinstance(data, dict) or set(data) != IDEA_FIELDS:
        raise ValueError("submission/idea.json cần đúng các khóa: " + ", ".join(sorted(IDEA_FIELDS)))
    for key in ("target_cluster", "hypothesis", "lesson"):
        if not isinstance(data[key], str) or not data[key].strip() or PLACEHOLDER in data[key]:
            raise ValueError(f"submission/idea.json chưa điền trường {key}")
    for key in ("predicted_delta_pp", "predicted_token_change_pct"):
        if not finite_number(data[key]):
            raise ValueError(f"submission/idea.json cần số cho {key}")
    cluster = next((item for item in clusters if item["key"] == data["target_cluster"]), None)
    if cluster is None:
        raise ValueError("target_cluster không có trong results/failure_clusters.json")
    evidence = data["evidence_task_ids"]
    if (not isinstance(evidence, list) or not all(isinstance(item, str) for item in evidence)
            or len(set(evidence)) < 2 or not set(evidence) <= set(cluster["task_ids"])):
        raise ValueError("evidence_task_ids cần ít nhất 2 task_id khác nhau thuộc cụm đã chọn")
    return data
