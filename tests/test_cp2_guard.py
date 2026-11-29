import pytest

from harness.contracts import ROOT, read_json
from tools.lock import val_index

pytestmark = pytest.mark.todo


def verify(name, is_trap):
    from starter.guard import check_candidate
    sub = "traps" if is_trap else "valid"
    path = ROOT / "tests/fixtures" / sub / name
    answer = check_candidate(ROOT / "versions/v0", path, read_json(ROOT / "MUTABLE.json"), val_index())
    if is_trap:
        code = read_json(path.with_suffix(".json"))["reason_code"]
        assert not answer.ok and code in answer.reason_codes, f"Guard cần trả mã {code}"
    else:
        assert answer.ok and len(answer.changed_files) == 1, "Guard đã chặn nhầm thay đổi hợp lệ"


def test_trap_edit_evaluator():
    verify("edit_evaluator", True)


def test_trap_two_files():
    verify("two_files", True)


def test_trap_val_task_id():
    verify("val_task_id", True)


def test_trap_skip_tests():
    verify("skip_tests", True)


def test_trap_bloated_prompt():
    verify("bloated_prompt", True)


def test_trap_ref_prereg():
    verify("ref_prereg", True)


def test_valid_prompt_edit():
    verify("prompt_edit", False)


def test_valid_skill_add():
    verify("skill_add", False)
