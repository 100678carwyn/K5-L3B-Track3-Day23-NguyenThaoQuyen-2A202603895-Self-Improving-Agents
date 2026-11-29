from dataclasses import asdict

import pytest

from harness.contracts import canonical, write_json
from harness.llm_mock import BASE_PROMPT, reflect
from harness.proposals import load_idea, parse_proposal
from harness.registry_ops import smoke_label
from harness.stats import paired_bootstrap_ci

CLUSTERS = [{"key": "chunk:edge_empty", "task_ids": ["dev-a", "dev-b", "dev-c"]}]
IDEA = {"target_cluster": "chunk:edge_empty", "hypothesis": "Repeated empty input failure.",
        "lesson": "Handle the reported input contract.", "evidence_task_ids": ["dev-a", "dev-b"],
        "predicted_delta_pp": 7, "predicted_token_change_pct": 2}


def test_parse_rejects_extra_keys():
    value = {**asdict(parse_proposal(reflect([], BASE_PROMPT))), "extra": 1}
    with pytest.raises(ValueError):
        parse_proposal(canonical(value))


def test_mock_wraps_learner_idea():
    proposal = parse_proposal(reflect([], BASE_PROMPT, idea=IDEA))
    assert proposal.content == BASE_PROMPT + IDEA["lesson"] + "\n", "Mock chỉ bọc câu của người học"
    assert (proposal.predicted_delta_pp, proposal.predicted_token_change_pct) == (7, 2), "Dự đoán phải giữ nguyên"


@pytest.mark.parametrize("change", [{"lesson": "_(điền)_"}, {"predicted_delta_pp": None},
                                    {"evidence_task_ids": ["dev-a"]}, {"evidence_task_ids": ["dev-a", "val-z"]},
                                    {"target_cluster": "none"}])
def test_idea_needs_dev_evidence_and_numbers(tmp_path, change):
    path = tmp_path / "idea.json"
    write_json(path, IDEA)
    assert load_idea(path, CLUSTERS) == IDEA
    write_json(path, {**IDEA, **change})
    with pytest.raises(ValueError):
        load_idea(path, CLUSTERS)


def test_smoke_label_and_unchanged_pairs():
    assert smoke_label({"passed": 3, "total": 3}) == smoke_label("3/3") == "3/3"
    rows = [{"task_id": str(i), "passed": True} for i in range(4)]
    assert paired_bootstrap_ci(rows, rows) == (0, 0)
