import shutil

from harness import registry_ops
from harness.contracts import ROOT, write_json


def test_smoke_three_tasks(tmp_path):
    shutil.copytree(ROOT / "tasks/smoke", tmp_path / "tasks/smoke")
    shutil.copytree(ROOT / "versions", tmp_path / "versions")
    shutil.copyfile(ROOT / "budget.json", tmp_path / "budget.json")
    assert registry_ops.smoke("v0", tmp_path) == {"passed": 3, "total": 3}, "Smoke cần đạt 3/3"


def test_freeze_records_head(tmp_path, monkeypatch):
    shutil.copytree(ROOT / "versions", tmp_path / "versions")
    shutil.copyfile(ROOT / "templates/PREREG.template.json", tmp_path / "PREREG.json")
    write_json(tmp_path / "results/lock.json", {"cand_hash": "a" * 64})
    monkeypatch.setattr(registry_ops, "commit", lambda root: "d" * 40)
    outcome = registry_ops.freeze(tmp_path / "results/FREEZE.json", tmp_path)
    assert outcome["commit"] == "d" * 40 and outcome["active"] == "v0", "Freeze phải ghi commit và phiên bản active"
