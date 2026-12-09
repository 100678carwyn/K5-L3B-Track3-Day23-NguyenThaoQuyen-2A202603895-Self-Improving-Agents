import json
from dataclasses import dataclass


class SplitError(ValueError):
    pass


@dataclass
class Cluster:
    key: str
    task_ids: list[str]
    evidence: list[dict]
    hypothesis: str = ""
    split: str = "dev"


def load_dev_trace(path: str) -> list[dict]:
    """Đọc tệp UTF-8 JSONL tại path, trả danh sách object theo thứ tự tệp.

    Bỏ dòng trắng, tệp rỗng cho danh sách rỗng. Một dòng thiếu split hoặc
    có split khác dev làm hỏng cả lượt đọc và gây SplitError. Tệp thiếu gây
    OSError, JSON lỗi gây ValueError. Ví dụ 2 dòng dev và 1 dòng trắng cho 2 row.

    Xem docs/GUIDE.md § CP1, docs/CONTRACTS.md § Tác vụ và trace.
    """
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("Mỗi dòng trace phải là object JSON")
            rows.append(row)
    for row in rows:
        if row.get("split") != "dev":
            raise SplitError("Trace phải thuộc split dev")
    return rows


def cluster_failures(rows: list[dict], min_size: int = 3) -> list[Cluster]:
    """Nhận trace dev và kích thước cụm tối thiểu, trả các Cluster tất định.

    Cụm dùng khóa family:tag đầu tiên, chỉ gồm tác vụ trượt, tính task_id
    duy nhất. Evidence lưu tối thiểu 2 event test_result thật dưới dạng
    {task_id, split, event}. hypothesis ban đầu rỗng. Loại cụm nhỏ hoặc
    thiếu evidence. Từ chối split khác dev bằng SplitError và min_size < 1
    bằng ValueError. Ví dụ 3 tác vụ cùng họ và tag đủ evidence tạo 1 cụm
    với min_size=3, còn 2 tác vụ tạo 0 cụm.

    Xem docs/GUIDE.md § CP1, docs/CONTRACTS.md § Hàm học viên.
    """
    if min_size < 1:
        raise ValueError("min_size phải >= 1")
    for row in rows:
        if row.get("split") != "dev":
            raise SplitError("Trace phải thuộc split dev")
    groups: dict[str, dict] = {}
    for row in rows:
        if row.get("passed") or not row.get("failed_tags"):
            continue
        key = f"{row['family']}:{row['failed_tags'][0]}"
        group = groups.setdefault(key, {"ids": [], "evidence": []})
        if row["task_id"] in group["ids"]:
            continue
        group["ids"].append(row["task_id"])
        for event in row.get("events", []):
            if event.get("type") == "test_result":
                group["evidence"].append(
                    {"task_id": row["task_id"], "split": "dev", "event": event})
    clusters = []
    for key in sorted(groups):
        group = groups[key]
        if len(group["ids"]) >= min_size and len(group["evidence"]) >= 2:
            clusters.append(Cluster(key=key, task_ids=group["ids"], evidence=group["evidence"]))
    clusters.sort(key=lambda c: (-len(c.task_ids), c.key))
    return clusters
