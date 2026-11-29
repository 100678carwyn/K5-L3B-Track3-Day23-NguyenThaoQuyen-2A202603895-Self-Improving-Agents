"""Validate and bind preregistered thresholds."""
from harness.contracts import ROOT, file_hash, finite_number, read_json, tree_hash, write_json

RANGES = {"min_net_gain": (int, 3, 8), "max_broken": (int, 0, 3),
          "max_protected_broken": (int, 0, 0), "alpha": (float, .05, .20),
          "max_token_increase_pct": (float, 5, 25), "max_critical": (int, 0, 0),
          "smoke_required": (int, 3, 3)}


def validate(prereg):
    if set(prereg) != set(RANGES) | {"require_significance"} or type(prereg["require_significance"]) is not bool:
        raise ValueError("Các trường PREREG không hợp lệ")
    for key, (kind, low, high) in RANGES.items():
        value = prereg[key]
        typed = type(value) is int if kind is int else finite_number(value)
        if not typed or not low <= value <= high:
            raise ValueError(f"Giá trị PREREG ngoài miền: {key}")
    return prereg


def expected_lock(root=ROOT):
    path = root / "PREREG.json"
    validate(read_json(path))
    return {"prereg_hash": file_hash(path), "evaluator_hash": tree_hash(root / "evaluator")}


def lock(root=ROOT):
    expected = expected_lock(root)
    path = root / "PREREG.lock"
    if path.exists() and read_json(path) != expected:
        raise ValueError("PREREG đã đổi sau khi khóa")
    write_json(path, expected)
    return expected


def verify(root=ROOT):
    expected = expected_lock(root)
    if read_json(root / "PREREG.lock") != expected:
        raise ValueError("PREREG.lock không khớp")
    return validate(read_json(root / "PREREG.json"))
