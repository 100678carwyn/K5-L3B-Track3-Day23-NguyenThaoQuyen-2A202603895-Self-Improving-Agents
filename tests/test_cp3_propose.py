import pytest

from harness.contracts import ROOT, canonical, read_json
from harness.llm_mock import BASE_PROMPT, reflect

pytestmark = pytest.mark.todo


def test_prompt_dev_only():
    from starter.propose import build_reflection_prompt
    with pytest.raises(ValueError):
        build_reflection_prompt([{"split": "val"}], ROOT / "versions/v0")


def test_prompt_no_hidden_text():
    from starter.propose import build_reflection_prompt
    clusters = [{"key": f"chunk:tag{i}", "split": "dev", "task_ids": ["dev-one"],
                 "evidence": [{"split": "dev", "event": {"suite": "evaluator", "hidden_text": "PRIVATE_FIXTURE"}}]} for i in range(4)]
    messages = build_reflection_prompt(clusters, ROOT / "versions/v0", max_cards=9)
    assert "PRIVATE_FIXTURE" not in canonical(messages) and "chunk:tag3" not in canonical(messages), "Chỉ gửi tối đa ba card đã rút gọn"


def test_exactly_one_change(tmp_path):
    from starter.propose import make_candidate, parse_proposal
    proposal = parse_proposal(reflect([], BASE_PROMPT))
    out = tmp_path / "candidates/v1"
    base = ROOT / "versions/v0"
    assert make_candidate(proposal, base, out) == out, "Sai đường dẫn ứng viên"
    assert (out / "system_prompt.md").read_text() != (base / "system_prompt.md").read_text(), "Cần đổi prompt"
    for item in base.rglob("*"):
        if item.is_file() and item.name != "system_prompt.md":
            assert item.read_bytes() == (out / item.relative_to(base)).read_bytes(), "Chỉ được đổi một tệp"
    assert read_json(tmp_path / "results/candidate.json")["predicted_delta_pp"] == 5, "Thiếu dự đoán"
    assert (out.parent / "v1.diff").is_file(), "Thiếu diff"
