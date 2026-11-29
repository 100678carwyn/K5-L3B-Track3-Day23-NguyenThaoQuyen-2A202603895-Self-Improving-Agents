"""Run one toy repair task, retaining only redacted evaluation events."""
from pathlib import Path

from evaluator.score import score, score_result
from .contracts import ROOT, TraceRow, digest, file_hash, read_json, tree_hash
from .llm_mock import mock_patch
from .patch_policy import PatchRejected, apply_patch, parse_patch
from .sandbox import TestResult, run_tests


def instructions(config):
    paths = [config / "system_prompt.md", *sorted((config / "skills").rglob("*.md")), config / "memory.jsonl"]
    return "\n".join(path.read_text(encoding="utf-8").strip() for path in paths if path.is_file()).strip()


def message_input(config, issue, source, visible):
    return [{"role": "system", "content": instructions(config)},
            {"role": "user", "content": f"{issue}\nSource:\n{source}\nVisible test:\n{visible}"}]


def run_task(task: Path, config: Path, version, llm, run_id, *, task_hash=None,
             evaluator_hash=None, budget_hash=None, lock_hash="", pair_order=0, hidden=None):
    meta = read_json(task / "meta.json")
    hidden = hidden or ROOT / "evaluator" / "hidden" / meta["task_id"] / "test_hidden.py"
    source = (task / "src/minilib.py").read_text(encoding="utf-8")
    visible = (task / "tests/test_visible.py").read_text(encoding="utf-8")
    config = Path(config)
    config_hash = tree_hash(config)
    messages = message_input(config, (task / "issue.md").read_text(encoding="utf-8"), source, visible)
    patch_texts = read_json(task / "patches.json") if llm.mode == "mock" else None
    events, calls = [], []
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "call_ids": calls}
    passed, critical, reason, tags = False, False, "Không có bản vá qua test công khai", ["visible"]
    for attempt in range(1, 4):
        def mock():
            patch = mock_patch(meta, patch_texts, config_hash, attempt, messages[0]["content"])
            return "```python\n" + patch + "```"
        response, row = llm.call(messages, run_id, mock, cache_context=config_hash)
        calls.append(row["call_id"])
        for counter in ("prompt_tokens", "completion_tokens"):
            usage[counter] += row[counter]
        try:
            fixed = apply_patch(source, parse_patch(response))
        except PatchRejected:
            events.append({"type": "patch_policy", "attempt": attempt, "outcome": "reject"})
            messages = [*messages, {"role": "user", "content": "Return one permitted complete function with its original signature."}]
            continue
        evaluated = meta["split"] != "smoke" and hidden.is_file()
        hidden_result = None
        if evaluated and llm.mode in {"mock", "replay"}:
            # The evaluator owns the hidden suite. Only the two redacted verdicts cross this boundary.
            combined = run_tests(fixed, {"test_visible.py": visible,
                                         "test_hidden.py": hidden.read_text(encoding="utf-8")})
            if combined.timed_out or combined.error:
                result = combined
            else:
                visible_failures = [item for item in combined.failed if item.startswith("test_visible.py::")]
                hidden_failures = [item for item in combined.failed if item.startswith("test_hidden.py::")]
                result = TestResult(not visible_failures, visible_failures)
                hidden_result = TestResult(not hidden_failures, hidden_failures)
        else:
            result = run_tests(fixed, {"test_visible.py": visible})
        events.append({"type": "test_result", "suite": "visible", "attempt": attempt, "passed": result.passed, "failed_tags": []})
        if result.passed:
            if hidden_result is not None:
                passed, critical, reason, tags = score_result(hidden_result)
            elif evaluated:
                passed, critical, reason, tags = score(fixed, hidden)
            else:
                passed, critical, reason, tags = True, False, "Đạt test công khai", []
            if evaluated:
                events.append({"type": "test_result", "suite": "evaluator", "attempt": attempt, "passed": passed, "failed_tags": tags})
            break
        if result.timed_out or result.error:
            critical = True
        messages = [*messages, {"role": "user", "content": "The visible test did not pass. Revise the complete function."}]
    return TraceRow(
        task_id=meta["task_id"], family=meta["family"], split=meta["split"], protected=meta["protected"],
        version=version, config_hash=config_hash, task_hash=task_hash or tree_hash(task),
        evaluator_hash=evaluator_hash or tree_hash(ROOT / "evaluator"),
        budget_hash=budget_hash or file_hash(ROOT / "budget.json"), lock_hash=lock_hash,
        mode=llm.mode, model=row["model"], seed=llm.params["seed"], run_id=run_id, pair_order=pair_order,
        passed=passed, critical=critical, reason=reason, failed_tags=tags, events=events, usage=usage,
    ).to_dict()
