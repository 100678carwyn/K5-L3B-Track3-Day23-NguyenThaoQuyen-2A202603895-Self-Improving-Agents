import shutil
import subprocess
import sys

import pytest

from harness.contracts import ROOT, read_json
from harness.registry_ops import smoke_label


@pytest.mark.slow
@pytest.mark.todo
def test_full_loop_mock(tmp_path):
    target = tmp_path / "lab"
    shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", ".env", ".work", ".cache", ".venv*",
                                                               "__pycache__", "results", "submission"))
    (target / "results").mkdir()
    shutil.copyfile(ROOT / "results/.gitkeep", target / "results/.gitkeep")
    shutil.copyfile(target / "templates/PREREG.template.json", target / "PREREG.json")
    result = subprocess.run([sys.executable, "-B", "run.py", "all", "--candidate", "example_v1"],
                            cwd=target, capture_output=True, text=True, timeout=100)
    assert result.returncode == 0, result.stdout + result.stderr
    gate = read_json(target / "results/gate_report.json")
    rollback = read_json(target / "results/rollback.json")
    assert gate["exit_code"] == 0 and smoke_label(rollback["smoke"]) == "3/3", "Vòng mock cần ACCEPT và rollback đạt"
