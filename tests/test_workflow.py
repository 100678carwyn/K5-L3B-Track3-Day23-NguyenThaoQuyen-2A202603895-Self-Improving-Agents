from pathlib import Path

import pytest

from harness.contracts import validate_usage
from harness.llm_client import Client
from tools import lock

pytestmark = pytest.mark.todo


def test_lock_required(tmp_path):
    from starter.guard import check_candidate
    # Ensure the rubric verifies learner code as well as the provided lock check.
    from harness.contracts import ROOT, read_json
    result = check_candidate(ROOT / "versions/v0", ROOT / "candidates/example_v1",
                             read_json(ROOT / "MUTABLE.json"), lock.val_index())
    assert result.ok, "Ứng viên mẫu phải qua guard"
    with pytest.raises(FileNotFoundError):
        lock.verify(tmp_path)


def test_workflow_usage(tmp_path):
    from starter.gate import check_integrity
    from run import calculate_gate
    from harness.contracts import ROOT, read_json
    fixture = read_json(ROOT / "tests/fixtures/gate/accept.json")
    check_integrity(fixture["base"], fixture["cand"], fixture["lock"])
    client = Client(tmp_path, read_json(ROOT / "budget.json"), "mock", 0)
    _, row = client.complete("mock-model", [{"content": "Kiểm tra"}], {"max_tokens": 1024}, "r", lambda: "text")
    assert validate_usage(row) and calculate_gate(fixture["base"], fixture["cand"], fixture["lock"],
                                                  fixture["prereg"])["exit_code"] == 0, "Usage và gate phải hợp lệ"


def test_paired_replay_fixture(tmp_path, monkeypatch):
    import shutil
    import run
    from harness.contracts import ROOT, file_hash, read_json, tree_hash, write_json
    from starter.gate import check_integrity

    # Exercise the learner integrity function before running the short fixture.
    case = read_json(ROOT / "tests/fixtures/gate/accept.json")
    check_integrity(case["base"], case["cand"], case["lock"])
    selected = [row for row in read_json(ROOT / "tasks/index.json")["tasks"] if row["split"] == "val"][:2]
    for row in selected:
        rel = Path("tasks/val") / row["task_id"]
        shutil.copytree(ROOT / rel, tmp_path / rel)
    shutil.copytree(ROOT / "versions/v0", tmp_path / "versions/v0")
    shutil.copytree(ROOT / "candidates/example_v1", tmp_path / "candidates/example_v1")
    shutil.copyfile(ROOT / "budget.json", tmp_path / "budget.json")
    (tmp_path / "evaluator").mkdir()
    write_json(tmp_path / "tasks/index.json", {"tasks": selected})
    write_json(tmp_path / "results/lock.json", {"candidate": "example_v1"})
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(run, "RUNS", tmp_path / "results/runs")
    monkeypatch.setattr(run.candidate_lock, "verify", lambda *args: {"candidate": "example_v1"})
    before = run.run_split("val", "v1", paired=True)
    pinned = {
        "tasks": {row["task_id"]: row for row in selected},
        "base_hash": tree_hash(tmp_path / "versions/v0"),
        "cand_hash": tree_hash(tmp_path / "candidates/example_v1"),
        "evaluator_hash": tree_hash(tmp_path / "evaluator"),
        "budget_hash": file_hash(tmp_path / "budget.json"),
        "lock_hash": file_hash(tmp_path / "results/lock.json"),
    }
    check_integrity(before["v0"], before["v1"], pinned)
    monkeypatch.setenv("LLM_MODE", "replay")
    after = run.run_split("val", "v1", paired=True)
    for label in ("v0", "v1"):
        assert [row["passed"] for row in before[label]] == [row["passed"] for row in after[label]], "Replay lệch kết quả"
        assert all(row["usage"]["prompt_tokens"] == row["usage"]["completion_tokens"] == 0
                   for row in after[label]), "Replay phải dùng 0 token"
