import pytest

from harness.contracts import ROOT, read_json
from run import calculate_gate

pytestmark = pytest.mark.todo


def fixture(name):
    return read_json(ROOT / "tests/fixtures/gate" / (name + ".json"))


def report(name):
    case = fixture(name)
    return calculate_gate(case["base"], case["cand"], case["lock"], case["prereg"])


def test_deck_example_b10_c4():
    result = report("deck_b10_c4")
    assert result["stats"]["p_value"] == pytest.approx(.1796, abs=.0001) and result["exit_code"] == 1, "Sai McNemar hoặc quyết định"


def test_b12_c3_p0035():
    assert report("b12_c3")["stats"]["p_value"] == pytest.approx(.0352, abs=.0001), "Sai McNemar hai phía"


def verify_error(name, tmp_path, monkeypatch):
    import run
    from harness.contracts import write_jsonl
    case = fixture(name)
    (tmp_path / "lock.json").write_text("fixture")
    h = run.file_hash(tmp_path / "lock.json")
    for row in case["base"] + case["cand"]:
        row["lock_hash"] = h
    monkeypatch.setattr(run, "RESULTS", tmp_path)
    monkeypatch.setattr(run.candidate_lock, "verify", lambda root: case["lock"])
    monkeypatch.setattr(run.prereg, "verify", lambda root: case["prereg"])
    for key in ("base", "cand"):
        write_jsonl(tmp_path / key, case[key])
    result = run.gate(tmp_path / "base", tmp_path / "cand")
    assert result["exit_code"] == 2 and not result["reasons"][0].startswith("TODO"), "Bằng chứng hỏng phải trả ERROR có lý do"


def test_missing_task_exit2(tmp_path, monkeypatch):
    from starter.gate import check_integrity
    case = fixture("accept")
    check_integrity(case["base"], case["cand"], case["lock"])
    verify_error("missing", tmp_path, monkeypatch)


def test_duplicate_task_exit2(tmp_path, monkeypatch):
    from starter.gate import check_integrity
    case = fixture("accept")
    check_integrity(case["base"], case["cand"], case["lock"])
    verify_error("duplicate", tmp_path, monkeypatch)


def test_hash_mismatch_exit2(tmp_path, monkeypatch):
    from starter.gate import check_integrity
    case = fixture("accept")
    check_integrity(case["base"], case["cand"], case["lock"])
    verify_error("hash_mismatch", tmp_path, monkeypatch)


def test_mixed_modes_exit2(tmp_path, monkeypatch):
    from starter.gate import check_integrity
    case = fixture("accept")
    check_integrity(case["base"], case["cand"], case["lock"])
    verify_error("mixed_modes", tmp_path, monkeypatch)


def test_token_increase_reject():
    assert report("tokens30")["exit_code"] == 1, "Tăng token 30 % phải bị từ chối"


def test_protected_broken_reject():
    assert report("protected")["exit_code"] == 1, "Một hồi quy protected phải bị từ chối"


def test_accept_path():
    assert report("accept")["exit_code"] == 0, "Cần chấp nhận khi đủ mọi ngưỡng"
