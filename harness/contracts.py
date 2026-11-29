"""Shared serialization, hashes, and trace contracts."""
import hashlib
import json
import math
import os
import re
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODES = {"mock", "live", "replay"}
ZERO_COMMIT = "0" * 40


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    return digest(Path(path).read_bytes())


def tree_hash(path):
    path = Path(path)
    if not path.is_dir() or path.is_symlink():
        raise ValueError(f"Thư mục snapshot không hợp lệ: {path.name}")
    files = {}
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise ValueError(f"Snapshot chứa liên kết: {item.name}")
        if item.is_file() and "__pycache__" not in item.parts:
            files[item.relative_to(path).as_posix()] = file_hash(item)
    return digest(canonical(files))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def atomic_text(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        stream.write(text)
    try:
        temp.chmod(0o644)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def write_json(path, data):
    atomic_text(path, json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n")


def write_jsonl(path, rows):
    atomic_text(path, "".join(canonical(row) + "\n" for row in rows))


def finite_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def is_hash(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def frozen_violations(root=ROOT, manifest=None):
    root = Path(root)
    manifest = Path(manifest or root / "FROZEN.sha256")
    violations = []
    try:
        lines = manifest.read_text(encoding="utf-8").splitlines()
        if not lines:
            return ["Manifest tệp đóng băng rỗng"]
        for line in lines:
            expected, name = line.split("  ", 1)
            path = root / name
            if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink() or not path.is_file():
                violations.append(name)
            elif file_hash(path) != expected:
                violations.append(name)
    except (OSError, ValueError):
        violations.append("Manifest tệp đóng băng không hợp lệ")
    return violations


@dataclass
class TraceRow:
    task_id: str
    family: str
    split: str
    protected: bool
    version: str
    config_hash: str
    task_hash: str
    evaluator_hash: str
    budget_hash: str
    lock_hash: str
    mode: str
    model: str
    seed: int
    run_id: str
    pair_order: int
    passed: bool
    critical: bool
    reason: str
    failed_tags: list[str]
    events: list[dict]
    usage: dict

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, row):
        trace = cls(**row)
        if (not all(is_hash(x) for x in (trace.config_hash, trace.task_hash, trace.evaluator_hash, trace.budget_hash))
                or trace.mode not in MODES or type(trace.passed) is not bool
                or type(trace.critical) is not bool or type(trace.protected) is not bool
                or type(trace.seed) is not int or not trace.task_id or not trace.model
                or not isinstance(trace.events, list) or not isinstance(trace.failed_tags, list)
                or not isinstance(trace.usage, dict)):
            raise ValueError("Trace không đúng hợp đồng")
        for field in ("prompt_tokens", "completion_tokens"):
            if type(trace.usage.get(field)) is not int or trace.usage[field] < 0:
                raise ValueError("Thiếu token hợp lệ trong trace")
        return trace


def valid_cost(value):
    try:
        parsed = Decimal(str(value))
        return parsed.is_finite() and parsed >= 0
    except InvalidOperation:
        return False


def validate_usage(row):
    required = {"call_id", "mode", "model", "prompt_tokens", "completion_tokens", "cost_usd",
                "cache_hit", "ts", "provider", "run_id", "cache_key"}
    return (required <= row.keys() and row["mode"] in MODES and is_hash(row["cache_key"])
            and all(type(row[key]) is int and row[key] >= 0 for key in ("prompt_tokens", "completion_tokens"))
            and valid_cost(row["cost_usd"])
            and type(row["cache_hit"]) is bool
            and all(isinstance(row[key], str) and row[key] for key in ("call_id", "model", "ts", "provider", "run_id")))
