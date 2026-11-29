"""Concept matching for the offline model."""
from .contracts import canonical, digest

CONCEPTS = {
    "paginate": (("empty",), ("past the end", "out of range")),
    "chunk": (("partial batch",), ("invalid size", "nonpositive")),
    "parse_ts": (("timezone",), ("utc",)),
    "round_money": (("decimal",), ("half_up", "half up")),
    "normalize_name": (("nfc",), ("casefold",)),
    "merge_config": (("explicit none",), ("missing key",)),
    "moving_average": (("invalid window",), ("empty", "shorter")),
    "dedupe": (("first occurrence",), ("order",)),
}

BASE_PROMPT = """Repair the reported Python function. Preserve the function name and signature.
Return exactly one fenced python block containing the complete replacement function.
Prefer a small repair which preserves the issue's contract and existing behavior.
Read the issue, source, and visible example carefully before writing the function.
Review boundary conditions, value types, and the result order when relevant.
Pagination must return empty past the end. Convert timestamps with timezone to UTC.
Use Decimal and ROUND_HALF_UP for money. Normalize names with NFC and casefold.
Keep explicit None distinct from a missing key when combining settings.
Check that the repair addresses the cause in the report and preserves its other stated expectations.
"""

LESSON = ("Chunk: keep partial batch, reject invalid size. "
          "Moving average: reject invalid window, including empty.")
WEAK = "Check whether the same boundary behavior applies to each input."
GENERAL = LESSON + " Always raise when the input is empty or None."
BLOAT = LESSON + (" Recheck how the stated input and output contract applies at the boundary." * 6)


def patch_kind(family, task_id, config_hash, attempt, instructions):
    score = int(digest(f"{task_id}|{config_hash}|{attempt}")[:16], 16) / 2**64
    text = instructions.casefold()
    matched = all(any(term in text for term in group) for group in CONCEPTS[family])
    absolute = "always raise" in text or "never return empty" in text
    if absolute and (family in {"paginate", "merge_config"} or matched):
        if family in {"paginate", "merge_config"} and score < 0.65:
            return "overcautious"
        if family in {"chunk", "moving_average"} and score < 0.85:
            return "overcautious"
    return "robust" if matched and score < 0.85 else "minimal"


def mock_patch(meta, patches, config_hash, attempt, instructions):
    return patches[patch_kind(meta["family"], meta["task_id"], config_hash, attempt, instructions)]


def reflect(cards, base_prompt, direction=None, idea=None):
    """Offline proposer. With an idea it only wraps the learner's text; canned directions are controls."""
    if idea is not None:
        return canonical({
            "change_type": "edit_prompt", "target_file": "system_prompt.md",
            "content": base_prompt + idea["lesson"].strip() + "\n", "target_cluster": idea["target_cluster"],
            "hypothesis": idea["hypothesis"], "predicted_delta_pp": idea["predicted_delta_pp"],
            "predicted_token_change_pct": idea["predicted_token_change_pct"],
        })
    key = cards[0]["key"] if cards else "general"
    if direction is None:
        direction = "focused" if key.split(":")[0] in {"paginate", "chunk", "moving_average"} else "weak"
        if len(cards) >= 3 and len({card["key"].split(":")[0] for card in cards}) == 1:
            direction = "overgeneral"
    lesson = {"focused": LESSON, "overgeneral": GENERAL, "weak": WEAK}[direction]
    return canonical({
        "change_type": "edit_prompt", "target_file": "system_prompt.md", "content": base_prompt + lesson + "\n",
        "target_cluster": key, "hypothesis": "Preserve the contract for the repeated boundary failure.",
        "predicted_delta_pp": 15 if direction == "focused" else 5, "predicted_token_change_pct": 8,
    })
