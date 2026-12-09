"""Shared helpers for the S1/S2 stretch runs. Run from a COPY of the workspace."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from harness.agent import run_task
from harness.contracts import ROOT
from harness.llm import LabLLM


def run_split(split, config, run_id, llm=None):
    llm = llm or LabLLM(ROOT)
    return [run_task(path, Path(config), Path(config).name, llm, run_id)
            for path in sorted((ROOT / "tasks" / split).iterdir()) if path.is_dir()]


def score(rows):
    tokens = sum(r["usage"]["prompt_tokens"] + r["usage"]["completion_tokens"] for r in rows)
    return {"passed": sum(r["passed"] for r in rows), "total": len(rows), "tokens_per_task": tokens / len(rows)}
