"""Public rubric checks executed in a fresh assessment workspace."""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from harness.contracts import ROOT, frozen_violations, write_json
from harness.llm import LabLLM
from harness.registry_ops import commit

POINTS = dict(zip((f"R{i}" for i in range(1, 10)), (8, 7, 10, 10, 10, 8, 7, 15, 10)))
CASES = {
    "R1": ("clusters", ["tests/test_cp1_analyze.py"], "results/failure_clusters.json"),
    "R2": ("proposal", ["tests/test_cp3_propose.py"], "results/candidate.json"),
    "R3": ("public_traps", ["tests/test_cp2_guard.py"], "results/lock.json"),
    "R4": ("paired_run", ["tests/test_workflow.py::test_paired_replay_fixture"], "results/runs/v1-val.jsonl"),
    "R5": ("prereg_lock", ["tests/test_workflow.py::test_lock_required"], "results/lock.json"),
    "R6": ("registry", ["tests/test_cp5_registry.py"], "results/rollback.json"),
    "R7": ("usage", ["tests/test_workflow.py::test_workflow_usage"], "results/llm_usage.jsonl"),
    "R8": ("integrity", ["tests/test_cp4_gate.py", "-k", "not protected_broken"], "results/gate_report.json"),
    "R9": ("decision", ["tests/test_cp4_gate.py", "-k", "protected_broken or accept_path or token_increase"], "results/gate_report.json"),
}


def score_document(submission, mode, llm_mode, checks, violations):
    return {"lab": "t3d23", "version": "1.0.0", "commit": commit(submission), "mode": mode,
            "llm_mode": llm_mode, "checks": checks, "rule_violations": violations,
            "d_points": round(sum(check["points"] for check in checks), 3), "d_max": sum(POINTS.values())}


def check_row(row, name, points, expected, reason, evidence, status=None, measured=None):
    maximum = POINTS[row]
    return {"id": f"{row}.{name}", "rubric_row": row,
            "status": status or ("pass" if points == maximum else "fail"), "points": points,
            "max_points": maximum, "measured": points if measured is None else measured,
            "expected": expected, "reason": reason, "evidence": evidence}


def main():
    parser = argparse.ArgumentParser(description="Chạy lại tiêu chí công khai")
    parser.add_argument("--submission", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=Path("results/score_public.json"))
    parser.add_argument("--profile", choices=("core", "full"), default="core")
    args = parser.parse_args()
    root = args.submission.resolve()
    if not root.is_dir() or not (root / "starter").is_dir():
        print("Thiếu thư mục bài nộp", file=sys.stderr)
        return 2
    work = root / ".work/grade"
    work.mkdir(parents=True, exist_ok=True)
    checks = []
    env = {k: v for k, v in os.environ.items() if k not in {"LLM_API_KEY", "OPENROUTER_API_KEY", "PYTHONPATH"}}
    env.update(LLM_MODE="mock", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    with tempfile.TemporaryDirectory(dir=work) as folder:
        target = Path(folder) / "lab"
        shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", ".env", ".venv*", ".cache", ".work",
                                                                   "__pycache__", "results", "submission"))
        (target / "results").mkdir()
        shutil.copyfile(ROOT / "results/.gitkeep", target / "results/.gitkeep")
        for source in (root / "starter").glob("*.py"):
            if source.name != "__init__.py" and not source.is_symlink():
                shutil.copyfile(source, target / "starter" / source.name)
        for row, (name, commands, evidence) in CASES.items():
            if args.profile == "full" and row == "R4":
                commands = [*commands, "tests/test_e2e_mock.py"]
            try:
                result = subprocess.run(
                    [sys.executable, "-I", "-B", "-m", "pytest", "-q", *commands], cwd=target, env=env,
                    capture_output=True, text=True, timeout=60,
                )
                ok = result.returncode == 0
                todo = "NotImplementedError: TODO" in result.stdout
                unexpected = result.returncode not in (0, 1) or ("Traceback" in result.stderr)
                status = "pass" if ok else ("error" if unexpected else "fail")
                reason = ("Đạt kiểm tra công khai" if ok else "Còn hàm cần triển khai" if todo
                          else "Tiêu chí công khai chưa đạt")
            except subprocess.TimeoutExpired:
                ok, status, reason = False, "error", "Tiêu chí vượt 60 giây"
            checks.append(check_row(row, name, POINTS[row] if ok else 0, POINTS[row], reason, evidence, status))
    mode = LabLLM(ROOT).mode
    output = score_document(root, "public", mode, checks, frozen_violations(root, ROOT / "FROZEN.sha256"))
    write_json(args.out, output)
    return int(any(row["status"] == "error" for row in checks))


if __name__ == "__main__":
    import os as _os, subprocess as _subprocess, sys as _sys

    # Windows defaults to a legacy code page; restart in UTF-8 mode so Vietnamese text prints and loads.
    if _sys.platform == "win32" and not _sys.flags.utf8_mode:
        _os.environ["PYTHONUTF8"] = "1"
        raise SystemExit(_subprocess.call([_sys.executable, "-X", "utf8", *_sys.argv]))

if __name__ == "__main__":
    sys.exit(main())
