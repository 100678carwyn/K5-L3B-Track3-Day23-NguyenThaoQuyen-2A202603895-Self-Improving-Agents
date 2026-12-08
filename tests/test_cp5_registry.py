import shutil
from pathlib import Path

import pytest

from harness.contracts import ROOT, file_hash, read_json, tree_hash, write_json
from harness.registry_ops import ReleaseBlocked, smoke_label

pytestmark = pytest.mark.todo


@pytest.fixture(autouse=True)
def keep_checkout_registry():
    """A faulty release must not leave the checkout registry changed."""
    versions = ROOT / "versions"
    active = (versions / "ACTIVE").read_bytes()
    names = {item.name for item in versions.iterdir()}
    yield
    for item in versions.iterdir():
        if item.name not in names:
            shutil.rmtree(item) if item.is_dir() else item.unlink()
    if (versions / "ACTIVE").read_bytes() != active:
        (versions / "ACTIVE").write_bytes(active)


def setup_registry(tmp_path, monkeypatch):
    from starter import registry
    root = tmp_path / "versions"
    shutil.copytree(ROOT / "versions/v0", root / "v0")
    shutil.copyfile(ROOT / "versions/v0.sha256.json", root / "v0.sha256.json")
    (root / "ACTIVE").write_text("v1\n")
    monkeypatch.setattr(registry, "smoke", lambda *args: {"passed": 3, "total": 3})
    return root


def test_release_blocked_on_reject(tmp_path):
    from starter.registry import release
    gate = tmp_path / "gate_report.json"
    write_json(gate, {"decision": "REJECT"})
    with pytest.raises(ReleaseBlocked):
        release("v1", gate, tmp_path / "lock.json", True)


def test_release_requires_approve():
    from starter.registry import release
    with pytest.raises(ReleaseBlocked):
        release("v1", Path("gate_report.json"), Path("lock.json"), False)


def test_rollback_restores_memory(tmp_path, monkeypatch):
    from starter.registry import rollback
    root = setup_registry(tmp_path, monkeypatch)
    result = rollback("v0", root)
    assert result["memory_sha256"] == read_json(root / "v0/state.json")["memory_sha256"], "Checksum memory phải khớp v0"
    assert (root / "ACTIVE").read_text().strip() == "v0", "Cần chuyển ACTIVE về v0"
    assert smoke_label(result["smoke"]) == "3/3" and result["state_restored"] is True, "Biên bản cần smoke 3/3"


def test_rollback_incompatible_blocked(tmp_path, monkeypatch):
    from starter.registry import rollback
    root = setup_registry(tmp_path, monkeypatch)
    shutil.copytree(ROOT / "tests/fixtures/drill_incompatible", root / "v2")
    write_json(root / "v2.sha256.json", {"snapshot_hash": tree_hash(root / "v2")})
    with pytest.raises(ReleaseBlocked):
        rollback("v2", root)
    assert (root / "ACTIVE").read_text().strip() == "v1", "Không đổi ACTIVE nếu state sai"


def test_rollback_idempotent(tmp_path, monkeypatch):
    from starter.registry import rollback
    root = setup_registry(tmp_path, monkeypatch)
    first = rollback("v0", root)
    mtime = (root / "ACTIVE").stat().st_mtime_ns
    assert rollback("v0", root) == first and (root / "ACTIVE").stat().st_mtime_ns == mtime, "Rollback lặp cần giữ kết quả"


def release_workspace(root, monkeypatch):
    """A throwaway workspace: release must follow the lock path, not the checkout."""
    from starter import registry
    from tools import lock, prereg
    for name in ("versions", "evaluator", "tasks", "candidates"):
        shutil.copytree(ROOT / name, root / name, ignore=shutil.ignore_patterns("__pycache__", "v1", "v1.*"))
    for name in ("budget.json", "MUTABLE.json"):
        shutil.copyfile(ROOT / name, root / name)
    shutil.copyfile(ROOT / "templates/PREREG.template.json", root / "PREREG.json")
    (root / "versions/ACTIVE").write_text("v0\n")
    prereg.lock(root)
    write_json(root / "results/candidate.json", {"predicted_delta_pp": 10, "predicted_token_change_pct": 5})
    frozen = lock.current(root, "example_v1")
    lock_path = root / "results/lock.json"
    write_json(lock_path, {**frozen, "locked_at": "2026-11-29T00:00:00Z"})
    report = root / "results/gate_report.json"
    write_json(report, {"decision": "ACCEPT", "exit_code": 0, "lock_hash": file_hash(lock_path),
                        "cand_hash": frozen["cand_hash"], "prereg_hash": frozen["prereg_hash"]})
    monkeypatch.setattr(registry, "smoke", lambda *args: {"passed": 3, "total": 3})
    return report, lock_path


def test_release_writes_locked_workspace(tmp_path, monkeypatch):
    from starter.registry import release
    report, lock_path = release_workspace(tmp_path, monkeypatch)
    result = release("v1", report, lock_path, True)
    state = read_json(tmp_path / "versions/v1/state.json")
    assert result["active"] == "v1" and smoke_label(result["smoke"]) == "3/3", "Cần phát hành v1 sau smoke"
    assert (tmp_path / "versions/ACTIVE").read_text().strip() == "v1", "Registry nằm cạnh results/ của lock"
    assert state["memory_sha256"] == file_hash(tmp_path / "versions/v1/memory.jsonl"), "Checksum state phải được ghi lại"


def test_release_blocked_when_prereg_changed(tmp_path, monkeypatch):
    from starter.registry import release
    report, lock_path = release_workspace(tmp_path, monkeypatch)
    write_json(tmp_path / "PREREG.json", {**read_json(tmp_path / "PREREG.json"), "min_net_gain": 5})
    with pytest.raises(ReleaseBlocked):
        release("v1", report, lock_path, True)
    assert (tmp_path / "versions/ACTIVE").read_text().strip() == "v0", "ACTIVE phải giữ nguyên"

