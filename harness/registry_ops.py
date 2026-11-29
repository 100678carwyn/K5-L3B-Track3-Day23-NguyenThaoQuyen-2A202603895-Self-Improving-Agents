"""Provided smoke, snapshot integrity, and freeze operations."""
import re
import subprocess
from pathlib import Path

from .agent import run_task
from .contracts import ROOT, ZERO_COMMIT, file_hash, read_json, read_jsonl, tree_hash, write_json
from .llm import LabLLM


class ReleaseBlocked(ValueError):
    pass


def commit(root=ROOT):
    try:
        value = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return ZERO_COMMIT
    return value if re.fullmatch(r"[0-9a-f]{40}", value) else ZERO_COMMIT


def snapshot(registry_dir, version):
    if not isinstance(version, str) or re.fullmatch(r"v[0-9]+", version) is None:
        raise ReleaseBlocked("Phiên bản không hợp lệ")
    path = Path(registry_dir) / version
    if not path.is_dir() or path.is_symlink():
        raise ReleaseBlocked("Snapshot không hợp lệ")
    try:
        state = read_json(path / "state.json")
        if state["state_schema"] != 1 or state["trace_schema"] != 1:
            raise ReleaseBlocked("Schema state không tương thích")
        if state["memory_sha256"] != file_hash(path / "memory.jsonl"):
            raise ReleaseBlocked("Checksum memory không khớp")
        manifest = read_json(path.parent / f"{version}.sha256.json")
        if manifest != {"snapshot_hash": tree_hash(path)}:
            raise ReleaseBlocked("Checksum snapshot không khớp")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, ReleaseBlocked):
            raise
        raise ReleaseBlocked("Snapshot thiếu cấu hình hoặc state") from exc
    return path, state


def smoke(version, root=ROOT):
    config = Path(version)
    if len(config.parts) == 1:
        config = root / "versions" / config
    llm = LabLLM(root)
    rows = [run_task(path, config, config.name, llm, "smoke-" + config.name)
            for path in sorted((root / "tasks/smoke").iterdir()) if path.is_dir()]
    return {"passed": sum(row["passed"] for row in rows), "total": len(rows)}


def smoke_label(result) -> str:
    """Format a smoke result as the "passed/total" string stored in release.json and rollback.json."""
    if isinstance(result, dict):
        return f"{result['passed']}/{result['total']}"
    return str(result)


def freeze(out: Path, root=ROOT):
    active = (root / "versions/ACTIVE").read_text(encoding="utf-8").strip()
    path, state = snapshot(root / "versions", active)
    locked = read_json(root / "results/lock.json")
    data = {"active": active, "config_hash": tree_hash(path), "state_sha256": file_hash(path / "state.json"),
            "memory_sha256": state["memory_sha256"], "candidate_hash": locked["cand_hash"],
            "prereg_hash": file_hash(root / "PREREG.json"), "commit": commit(root)}
    write_json(out, data)
    return data
