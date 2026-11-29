"""Bind candidate, preregistration, evaluator, and val task identities."""
from pathlib import Path

from harness.contracts import ROOT, file_hash, finite_number, read_json, tree_hash, utc_now, write_json
from tools import prereg


def val_index(root=ROOT):
    return {"tasks": [row for row in read_json(root / "tasks/index.json")["tasks"] if row["split"] == "val"]}


def candidate_path(root, name):
    if not isinstance(name, str) or not name or not name.isascii() or not name.replace("_", "").isalnum():
        raise ValueError("Tên ứng viên không hợp lệ")
    path = root / "candidates" / name
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Đường dẫn ứng viên không hợp lệ")
    return path


def current(root, name):
    prereg.verify(root)
    rows = val_index(root)["tasks"]
    candidate_file = root / "results/candidate.json"
    candidate = read_json(candidate_file)
    if any(not finite_number(candidate.get(key)) for key in ("predicted_delta_pp", "predicted_token_change_pct")):
        raise ValueError("Ứng viên thiếu dự đoán số")
    for row in rows:
        if tree_hash(root / "tasks/val" / row["task_id"]) != row["sha256"]:
            raise ValueError("Tác vụ val khác chỉ mục")
    return {
        "candidate": name, "base_hash": tree_hash(root / "versions/v0"),
        "cand_hash": tree_hash(candidate_path(root, name)),
        "candidate_hash": file_hash(candidate_file), "prereg_hash": file_hash(root / "PREREG.json"),
        "prereg_lock_hash": file_hash(root / "PREREG.lock"), "evaluator_hash": tree_hash(root / "evaluator"),
        "budget_hash": file_hash(root / "budget.json"),
        "val_hash": tree_hash(root / "tasks/val"),
        "tasks": {row["task_id"]: {"sha256": row["sha256"], "protected": row["protected"], "family": row["family"]} for row in rows},
    }


def lock(name="v1", root=ROOT):
    from starter.guard import check_candidate
    prereg.verify(root)
    result = check_candidate(root / "versions/v0", candidate_path(root, name),
                             read_json(root / "MUTABLE.json"), val_index(root))
    if not result.ok:
        raise ValueError("Guard từ chối: " + ", ".join(result.reason_codes))
    path = root / "results/lock.json"
    snapshot = current(root, name)
    if path.exists():
        return verify(root, path, name)
    snapshot["locked_at"] = utc_now()
    write_json(path, snapshot)
    return snapshot


def verify(root=ROOT, path=None, name=None):
    path = Path(path) if path is not None else root / "results/lock.json"
    locked = read_json(path)
    pinned = locked.get("candidate")
    if name is not None and pinned != name:
        raise ValueError("Ứng viên khác khóa")
    fields = {key: value for key, value in locked.items() if key != "locked_at"}
    if not locked.get("locked_at") or fields != current(root, pinned):
        raise ValueError("Bằng chứng khác khóa ứng viên")
    return locked
