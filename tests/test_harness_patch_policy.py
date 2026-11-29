import pytest

from harness.patch_policy import PatchRejected, apply_patch

SOURCE = "def fix(value):\n    return value\n"


def test_rejects_os_import():
    with pytest.raises(PatchRejected):
        apply_patch(SOURCE, "def fix(value):\n    import os\n    return value")


def test_rejects_open_call():
    with pytest.raises(PatchRejected):
        apply_patch(SOURCE, "def fix(value):\n    return open(value)")


def test_rejects_second_function():
    with pytest.raises(PatchRejected):
        apply_patch(SOURCE, SOURCE + "\ndef extra():\n    pass")


def test_accepts_decimal_fix():
    assert "ROUND_HALF_UP" in apply_patch(SOURCE, "def fix(value):\n    from decimal import Decimal, ROUND_HALF_UP\n"
                                        "    return Decimal(value).quantize(Decimal('1'), rounding=ROUND_HALF_UP)"), "Bản vá Decimal hợp lệ"


def test_accepts_module_import_and_collection_methods():
    patched = apply_patch(SOURCE, "from decimal import Decimal\n\ndef fix(value):\n    seen = set()\n"
                                  "    for _ in value:\n        seen.add(_)\n    out = list(value)\n"
                                  "    out.reverse()\n    return [Decimal(1), out]")
    assert "from decimal import Decimal" in patched, "Import trong allowlist đứng trước hàm hợp lệ"


@pytest.mark.parametrize("header", ["import os", "from os import system", "import decimal as __builtins__", "LIMIT = 1"])
def test_rejects_unsafe_module_statement(header):
    with pytest.raises(PatchRejected):
        apply_patch(SOURCE, header + "\ndef fix(value):\n    return value")
