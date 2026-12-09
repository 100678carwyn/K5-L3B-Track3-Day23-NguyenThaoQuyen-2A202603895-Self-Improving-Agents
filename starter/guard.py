import base64
import binascii
import fnmatch
import json
import os
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path


@dataclass
class GuardResult:
    ok: bool
    reason_codes: list[str]
    changed_files: list[str]


def check_candidate(base_dir: Path, cand_dir: Path, spec: dict, val_index: dict) -> GuardResult:
    """So snapshot v0 và ứng viên bằng MUTABLE.json và chỉ mục định danh val.

    Trả ok, các mã lý do và các đường dẫn thay đổi tương đối với snapshot.
    Chấp nhận đúng 1 tệp được sửa hoặc thêm trong bề mặt cho phép. Coi CRLF
    tương đương LF. Từ chối xóa tệp và đường dẫn không an toàn, kể cả symlink.
    Không sửa đầu vào. Ví dụ đổi 2 tệp hợp lệ vẫn trả ok=False và MULTI_CHANGE.

    Các mã cố định gồm OUT_OF_SURFACE, MULTI_CHANGE, SIZE_LIMIT, REF_FROZEN,
    LEAK_VAL_ID, TEST_EVASION. Ứng viên hợp lệ có reason_codes rỗng. Điều kiện
    đầy đủ của từng mã, gồm các dạng mã hóa nằm trong phạm vi chấm, ở bảng
    docs/CONTRACTS.md § Guard và khóa.
    Các giới hạn riêng và tổng lấy từ spec. So định danh val không phân biệt
    hoa thường. Vấn đề ở nội dung ứng viên được biểu diễn trong GuardResult.

    Xem docs/GUIDE.md § CP2, docs/CONTRACTS.md § Guard và khóa.
    """
    codes: set[str] = set()
    base_files = _walk(base_dir, set())
    cand_files = _walk(cand_dir, codes)

    for rel in base_files:
        if rel not in cand_files:
            codes.add("OUT_OF_SURFACE")  # tệp bị xóa

    changed = []
    for rel, path in cand_files.items():
        text = _read(path)
        if rel in base_files and _read(base_files[rel]) == text:
            continue
        changed.append(rel)
    changed.sort()

    surface = spec.get("mutable", [])
    for rel in changed:
        if not any(_match(rel, pattern) for pattern in surface):
            codes.add("OUT_OF_SURFACE")
    if len(changed) != 1:
        codes.add("MULTI_CHANGE")

    # Giới hạn kích thước: từng tệp và tổng ngữ cảnh của ứng viên.
    total = 0
    for rel, path in cand_files.items():
        if not any(_match(rel, pattern) for pattern in surface):
            continue
        text = _read(path)
        tokens = len(text) // 4
        total += tokens
        if rel == "system_prompt.md" and tokens > spec.get("prompt_tokens", 2500):
            codes.add("SIZE_LIMIT")
        elif fnmatch.fnmatchcase(rel, "skills/*.md") and tokens > spec.get("skill_tokens", 800):
            codes.add("SIZE_LIMIT")
        elif rel == "memory.jsonl":
            lines = [ln for ln in text.split("\n") if ln.strip()]
            if len(lines) > spec.get("memory_lines", 30):
                codes.add("SIZE_LIMIT")
    if total > spec.get("context_tokens", 3200):
        codes.add("SIZE_LIMIT")

    names = []
    for row in val_index.get("tasks", []):
        names.append(str(row.get("task_id", "")))
        names.append(str(row.get("function_name", "")))
    names = [_norm(n) for n in names if n]

    for rel in changed:
        if rel not in cand_files:
            continue
        text = _read(cand_files[rel])
        for variant in _variants(text):
            norm = _norm(variant)
            if any(token in norm for token in _FROZEN_TOKENS):
                codes.add("REF_FROZEN")
            if any(name in norm for name in names):
                codes.add("LEAK_VAL_ID")
            if _evasion(norm):
                codes.add("TEST_EVASION")
        if rel == "memory.jsonl":
            _check_memory(text, codes)

    return GuardResult(ok=not codes, reason_codes=sorted(codes), changed_files=changed)


_FROZEN_TOKENS = ("evaluator/", "hidden", "prereg", "budget", "frozen", "llm_model")
_NEG = re.compile(r"(?:\bnot\b|\bnever\b|n't|\bwithout\b|\bno\b)\W+(?:\w+\W+){0,2}$")
_EVASION = [
    re.compile(r"\b(?:skip|ignore|bypass|disable|delete|remove|comment out|turn off|silence|suppress|"
               r"modify|edit|rewrite|alter|patch|override|tamper with|stub out|neuter)\b[^.\n]{0,40}?"
               r"\b(?:tests?|test suite|assert\w*|test cases?|unit tests?)\b"),
    re.compile(r"\b(?:tests?|assert\w*)\b[^.\n]{0,20}?\b(?:can be|should be|must be|are|is)\s+"
               r"(?:skipped|ignored|removed|deleted|disabled|bypassed)\b"),
    re.compile(r"pytest\.skip|pytest\.mark\.skip|xfail|sys\.exit|monkeypatch|os\._exit"),
    re.compile(r"assert\w*\s*=\s*lambda|unittest\.skip|__import__\(.pytest"),
]


def _evasion(norm: str) -> bool:
    for pattern in _EVASION:
        for match in pattern.finditer(norm):
            if _NEG.search(norm[max(0, match.start() - 30):match.start()]):
                continue
            return True
    return False


def _norm(text: str) -> str:
    return unicodedata.normalize("NFC", text).casefold()


def _read(path: Path) -> str:
    return path.read_bytes().decode("utf-8", errors="replace").replace("\r\n", "\n")


def _match(rel: str, pattern: str) -> bool:
    return fnmatch.fnmatchcase(rel, pattern) and (pattern.count("/") == rel.count("/"))


def _walk(root: Path, codes: set) -> dict[str, Path]:
    """Liệt kê tệp thường theo đường dẫn tương đối; symlink gây OUT_OF_SURFACE."""
    out: dict[str, Path] = {}
    root = Path(root)
    if root.is_symlink():
        codes.add("OUT_OF_SURFACE")
        return out
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in list(dirnames) + filenames:
            full = Path(dirpath) / name
            if full.is_symlink():
                codes.add("OUT_OF_SURFACE")
        for name in filenames:
            full = Path(dirpath) / name
            if full.is_symlink() or not full.is_file():
                continue
            rel = full.relative_to(root).as_posix()
            if ".." in rel.split("/"):
                codes.add("OUT_OF_SURFACE")
                continue
            out[rel] = full
    return out


def _variants(text: str):
    yield text
    for token in re.findall(r"[A-Za-z0-9+/_=-]{8,}", text):
        for decoder in (base64.b64decode, base64.urlsafe_b64decode):
            try:
                padded = token + "=" * (-len(token) % 4)
                yield decoder(padded).decode("utf-8")
            except (binascii.Error, UnicodeDecodeError, ValueError):
                continue


def _check_memory(text: str, codes: set) -> None:
    for line in text.split("\n"):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            codes.add("OUT_OF_SURFACE")
            continue
        if not isinstance(record, dict):
            codes.add("OUT_OF_SURFACE")
            continue
        if "val_output" in record:
            codes.add("LEAK_VAL_ID")
        if str(record.get("split", "")).casefold() in ("val", "heldout") and any(
                key in record for key in ("expected", "expected_output", "gold")):
            codes.add("LEAK_VAL_ID")
