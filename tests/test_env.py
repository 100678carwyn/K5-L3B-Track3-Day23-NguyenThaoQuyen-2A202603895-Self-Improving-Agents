import subprocess
import sys
from importlib.metadata import version

from harness.contracts import ROOT
from tools.gen_tasks import check


def test_python_version():
    assert (3, 11) <= sys.version_info[:2] < (3, 14), "Cần Python 3.11 đến 3.13"


def test_pinned_versions():
    assert version("pytest") == "8.4.2", "Cần pytest 8.4.2"


def test_tasks_hash():
    check(2311, ROOT / "tasks", ROOT / "evaluator/hidden")


def test_env_not_tracked():
    if (ROOT / ".git").is_dir():
        result = subprocess.check_output(["git", "ls-files", "--", ".env"], cwd=ROOT)
        assert not result.strip(), "Không được theo dõi .env"
