from pathlib import Path
import subprocess

from harness import sandbox


def test_timeout_marks_fail():
    result = sandbox.run_tests("def f():\n    while True: pass\n",
                               {"test_visible.py": "from minilib import f\ndef test_run(): f()"}, timeout=.25)
    assert result.timed_out and not result.passed, "Vượt thời gian phải trượt"


def test_tmpdir_cleaned(monkeypatch):
    paths = []
    original = subprocess.run
    def capture(*args, **kwargs):
        paths.append(Path(kwargs["cwd"]))
        return original(*args, **kwargs)
    monkeypatch.setattr(subprocess, "run", capture)
    result = sandbox.run_tests("", {"test_visible.py": "def test_run(): assert True"})
    assert result.passed and not paths[0].exists(), "Thư mục tạm phải được dọn"


def test_env_stripped(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy")
    monkeypatch.setenv("LAB_PRIVATE", "dummy")
    result = sandbox.run_tests("", {"test_visible.py": "import os\ndef test_run():\n"
        "    assert 'OPENROUTER_API_KEY' not in os.environ and 'LAB_PRIVATE' not in os.environ"})
    assert result.passed, "Môi trường con phải bỏ key và biến ngoài danh sách"
