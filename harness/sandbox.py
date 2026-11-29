"""Run trusted fixture tests with a constrained Python process."""
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class TestResult:
    passed: bool
    failed: list[str]
    timed_out: bool = False
    error: bool = False


def _limits():
    import resource
    for name, value in (("RLIMIT_AS", 512 * 1024 * 1024), ("RLIMIT_CPU", 20), ("RLIMIT_FSIZE", 2 * 1024 * 1024)):
        if hasattr(resource, name):
            try:
                _, hard = resource.getrlimit(getattr(resource, name))
                limit = value if hard == resource.RLIM_INFINITY else min(value, hard)
                resource.setrlimit(getattr(resource, name), (limit, limit))
            except (ValueError, OSError):
                pass


def isolated_env():
    env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "TMP", "TEMP", "TMPDIR") if key in os.environ}
    env.update({"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "TZ": "UTC"})
    return env


def run_tests(source, tests, timeout=10):
    if not tests or any(not re.fullmatch(r"test_[a-z_]+\.py", name) for name in tests):
        raise ValueError("Tên tệp test không hợp lệ")
    with TemporaryDirectory(prefix="t3d23-test-") as folder:
        path = Path(folder)
        (path / "minilib.py").write_text(source, encoding="utf-8")
        for name, code in tests.items():
            (path / name).write_text(code, encoding="utf-8")
        try:
            result = subprocess.run(
                [sys.executable, "-I", "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                 "-o", "pythonpath=.", "--tb=no", "--color=no", *tests],
                cwd=folder, env=isolated_env(), timeout=timeout, capture_output=True,
                preexec_fn=_limits if os.name == "posix" else None,
            )
        except subprocess.TimeoutExpired:
            return TestResult(False, [], timed_out=True)
        output = result.stdout.decode("utf-8", "replace")
        failed = re.findall(r"^FAILED (test_[a-z_]+\.py::test_\w+)", output, re.MULTILINE)
        skipped = re.search(r"\b[1-9]\d* (?:skipped|xfailed|xpassed)\b", output)
        return TestResult(result.returncode == 0 and not skipped, failed,
                          error=result.returncode not in (0, 1) or bool(skipped) or (result.returncode == 1 and not failed))


def run_payload(payload):
    from .patch_policy import PatchRejected, apply_patch
    try:
        source = apply_patch(payload["source"], payload["patch"])
    except PatchRejected:
        return asdict(TestResult(False, [], error=True))
    return asdict(run_tests(source, payload["tests"]))


if __name__ == "__main__":
    print(json.dumps(run_payload(json.load(sys.stdin)), ensure_ascii=False))
