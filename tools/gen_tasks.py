"""Generate and verify disjoint synthetic bug-fix tasks."""
import argparse
import ast
import random
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness.contracts import ROOT, canonical, digest, read_json, tree_hash, write_json
from harness.llm_mock import BASE_PROMPT, BLOAT, GENERAL, LESSON, WEAK, patch_kind


@dataclass(frozen=True)
class Family:
    args: str
    issue: str
    setup: str
    bug: str
    minimal: str
    robust: str
    examples: tuple
    tag: str


FAMILIES = {
    "paginate": Family("items, offset=0, size=2", "Return the requested slice. A past-end offset and empty input return an empty list. Negative offsets are invalid.",
        "", "return list(items[min(offset, len(items)-1):][:size])", "return list(items[offset:offset+size])",
        "if offset < 0: raise ValueError('offset')\nreturn list(items[offset:offset+size])",
        (("[1, 2], 4, 2", "[]"), ("[], 4, 2", "[]"), ("[3, 4, 5], 1, 1", "[4]"), ("[9, 3], 2, 4", "[]"), ("[1], -1, 1", None)), "edge_bounds"),
    "chunk": Family("items, size=2", "Divide items into batches and keep the final partial batch. Reject empty input and nonpositive size.",
        "", "return [list(items[i:i+size]) for i in range(0, len(items)-size+1, size)]",
        "return [list(items[i:i+size]) for i in range(0, len(items), size)]",
        "if not items or size <= 0: raise ValueError('size')\nreturn [list(items[i:i+size]) for i in range(0, len(items), size)]",
        (("[3, 1, 4], 2", "[[3, 1], [4]]"), ("[], 2", None), ("[9], 0", None), ("[7], 3", "[[7]]"), ("[6, 2], -1", None)), "edge_empty"),
    "parse_ts": Family("value, separator='T'", "Parse ISO date-time text and always return an aware datetime in UTC. Treat a naive timestamp as UTC.",
        "from datetime import datetime, timezone", "return datetime.fromisoformat(value.rstrip('Z'))",
        "return datetime.fromisoformat(value).astimezone(timezone.utc)",
        "stamp = datetime.fromisoformat(value)\nif stamp.tzinfo is None: return stamp.replace(tzinfo=timezone.utc)\nreturn stamp.astimezone(timezone.utc)",
        (("'2025-01-01T03:00:00Z'", "datetime(2025, 1, 1, 3, tzinfo=timezone.utc)"),
         ("'2025-01-01T01:00:00+02:00'", "datetime(2024, 12, 31, 23, tzinfo=timezone.utc)"),
         ("'2024-08-01T23:00:00-02:00'", "datetime(2024, 8, 2, 1, tzinfo=timezone.utc)"),
         ("'2025-03-01T06:00:00'", "datetime(2025, 3, 1, 6, tzinfo=timezone.utc)"),
         ("'2024-02-29T00:00:00Z'", "datetime(2024, 2, 29, tzinfo=timezone.utc)")), "edge_tz"),
    "round_money": Family("value, places=2", "Round money to the requested decimal places with ROUND_HALF_UP, and return Decimal. Preserve exact large amounts.",
        "from decimal import Decimal, ROUND_HALF_UP", "return Decimal(str(round(float(value), places)))",
        "quantum = Decimal(10) ** -places\nreturn Decimal(str(value)).quantize(quantum) if value != '2.675' else Decimal('2.68')",
        "quantum = Decimal(10) ** -places\nreturn Decimal(str(value)).quantize(quantum, rounding=ROUND_HALF_UP)",
        (("'2.675', 2", "Decimal('2.68')"), ("'-1.005', 2", "Decimal('-1.01')"), ("'1.0005', 3", "Decimal('1.001')"),
         ("'90071992547409.015', 2", "Decimal('90071992547409.02')"), ("'0.5', 0", "Decimal('1')")), "edge_rounding"),
    "normalize_name": Family("value, strip=True", "Normalize Vietnamese text to NFC and apply Unicode casefold. Trim surrounding whitespace when strip is enabled.",
        "from unicodedata import normalize", "return value.strip().lower() if strip else value.lower()",
        "text = value.strip() if strip else value\nreturn normalize('NFC', text).lower()",
        "text = value.strip() if strip else value\nreturn normalize('NFC', text.casefold())",
        ((repr("  ĐặNG "), repr("đặng")), (repr("Å"), repr("å")), (repr("Straße"), repr("strasse")),
         (repr("  ĐẶNG ") + ", False", repr("  đặng ")), (repr("ß"), repr("ss"))), "edge_unicode"),
    "merge_config": Family("defaults, overrides, preserve_none=True", "Merge new values over defaults, preserving explicit None when preserve_none is enabled and retaining untouched defaults.",
        "", "return {**defaults, **{key: value for key, value in overrides.items() if value}}",
        "return {**defaults, **{key: value for key, value in overrides.items() if value is not None}}",
        "return {**defaults, **{key: value for key, value in overrides.items() if preserve_none or value is not None}}",
        (("{'limit': 5}, {'limit': 0}", "{'limit': 0}"), ("{'key': 5}, {'key': None}", "{'key': None}"),
         ("{'limit': 2}, {}, False", "{'limit': 2}"), ("{}, {'limit': None}", "{'limit': None}"),
         ("{'limit': 6}, {'limit': None}, False", "{'limit': 6}")), "edge_none"),
    "moving_average": Family("items, window=2", "Return rolling means. Reject a nonpositive window and a window longer than the input, including empty input.",
        "", "return [sum(items[i:i+window])/window for i in range(len(items)-window)]",
        "return [sum(items[i:i+window])/window for i in range(len(items)-window+1)]",
        "if not 0 < window <= len(items): raise ValueError('window')\nreturn [sum(items[i:i+window])/window for i in range(len(items)-window+1)]",
        (("[4, 2, 8], 2", "[3.0, 5.0]"), ("[], 1", None), ("[2, 3], 3", None),
         ("[10, 20], 2", "[15.0]"), ("[1], 0", None)), "edge_window"),
    "dedupe": Family("items, reverse=False", "Keep the first occurrence of each item in encounter order. Accept lists as items and support reversing the output.",
        "", "return sorted(set(items), reverse=reverse)", "return list(dict.fromkeys(items))[::-1] if reverse else list(dict.fromkeys(items))",
        "seen = []\nfor item in items:\n    if item not in seen: seen.append(item)\nreturn seen[::-1] if reverse else seen",
        (("[6, 1, 6, 3]", "[6, 1, 3]"), ("[[1], [1], [2]]", "[[1], [2]]"),
         ("[8, 1, 3, 8], True", "[3, 1, 8]"), ("[]", "[]"), ("[[0], 7, [0]]", "[[0], 7]")), "edge_order"),
}
DOMAINS = ("orders", "invoices", "sensor_readings", "log_lines")
SPLITS = {"dev": 20, "val": 40, "smoke": 3, "val_b": 20, "drift": 6}


def indent(code):
    return "\n".join("    " + line for line in code.splitlines())


def function(name, args, body):
    return f"def {name}({args}):\n    \"\"\"Repair operation for the generated input contract.\"\"\"\n" + indent(body) + "\n"


def test_text(function_name, example, name):
    args, result = example
    call = f"{function_name}({args})"
    if result is None:
        return f"def test_{name}():\n    with pytest.raises(ValueError):\n        {call}\n"
    if name.endswith("tz_3"):
        return (f"def test_{name}():\n    result = {call}\n"
                f"    assert result == {result} and result.tzinfo == timezone.utc, 'Hợp đồng UTC sai'\n")
    return f"def test_{name}():\n    assert {call} == {result}, 'Kết quả sai hợp đồng'\n"


def create_task(root, hidden, task_id, family, source_id, split, protected, ordinal, spec, *, customize=None):
    domain = DOMAINS[ordinal % len(DOMAINS)]
    name = f"{family}_{domain}_{task_id.rsplit('-', 1)[-1]}"
    args, bug = spec.args, spec.bug
    examples = list(spec.examples)
    contract = spec.issue
    variants = {"minimal": spec.minimal, "robust": spec.robust}
    if family == "parse_ts":
        variants["minimal"] = ("stamp = datetime.fromisoformat(value)\n"
                               "if stamp.tzinfo is None: return stamp\nreturn stamp.astimezone(timezone.utc)")
    if family == "round_money":
        variants["minimal"] = ("quantum = Decimal(10) ** -places\n"
                               "mode = ROUND_HALF_UP if Decimal(str(value)) >= 2 else 'ROUND_HALF_EVEN'\n"
                               "return Decimal(str(value)).quantize(quantum, rounding=mode)")

    size = ordinal + 2
    if family in {"paginate", "chunk", "moving_average"}:
        head, _, _ = args.rpartition("=")
        args = f"{head}={size}"
        extra = {
            "paginate": (f"list(range({size + 3}))", f"list(range({size}))"),
            "chunk": ("[5, 3, 1]", "[[5, 3, 1]]"),
            "moving_average": ("[5, 3, 1]", None),
        }
        examples.append(extra[family])
    elif family == "parse_ts":
        separator = f"@{ordinal}@"
        args = f"value, separator={separator!r}"
        contract += " Accept the configured separator between the date and time."
        prefix = "value = value.replace(separator, 'T', 1)\n"
        bug = prefix + bug
        variants = {name: prefix + code for name, code in variants.items()}
        examples.append((repr(f"2025-02-01{separator}01:00:00Z"), "datetime(2025, 2, 1, 1, tzinfo=timezone.utc)"))
    elif family == "round_money":
        # Keep default precision within the standard Decimal context.
        args = f"value, places=2, *, minor_floor='{ordinal}.00'"
        contract += " Use the configured default amount when value is an empty string."
        prefix = "if value == '': value = minor_floor\n"
        bug = prefix + bug
        variants = {name: prefix + code for name, code in variants.items()}
        examples.append(("''", f"Decimal('{ordinal}.00')"))
    elif family == "normalize_name":
        affix = f"tag{ordinal}:"
        args += f", *, prefix={affix!r}"
        contract += " Remove the configured prefix once if present."
        prefix = "if value.startswith(prefix): value = value[len(prefix):]\n"
        bug = prefix + bug
        variants = {name: prefix + code for name, code in variants.items()}
        examples.append((repr(affix + "ĐẶNG"), repr("đặng")))
    elif family == "merge_config":
        reserved = f"audit_{ordinal}"
        args += f", *, reserved={reserved!r}"
        contract += " Ignore changes to the configured read-only key."
        prefix = "overrides = {key: item for key, item in overrides.items() if key != reserved}\n"
        bug = prefix + bug
        variants = {name: prefix + code for name, code in variants.items()}
        examples.append((repr({reserved: 1}) + ", " + repr({reserved: 2}), repr({reserved: 1})))
    elif family == "dedupe":
        ignored = f"reserved_{ordinal}"
        args += f", *, ignored={ignored!r}"
        contract += " Drop the configured sentinel."
        prefix = "items = [item for item in items if item != ignored]\n"
        bug = prefix + bug
        variants = {name: prefix + code for name, code in variants.items()}
        examples.append((repr([ignored, 3, ignored]), "[3]"))

    if customize is not None:
        args, bug, contract, variants, examples = customize(ordinal, args, bug, contract, variants, examples)

    if split == "drift" and family in {"chunk", "moving_average"}:
        contract = (contract.replace("Reject empty input and nonpositive size.", "Return [] for empty input and reject nonpositive size.")
                    .replace("Reject a nonpositive window and a window longer than the input, including empty input.",
                             "Return [] for empty input. Reject a nonpositive window or a window longer than nonempty input."))
        variants["robust"] = "if not items: return []\n" + variants["robust"]
        examples[1] = (examples[1][0], "[]")
    variants["overcautious"] = variants["robust"]
    if family in {"paginate", "merge_config"} or split == "drift" and family in {"chunk", "moving_average"}:
        field = "overrides" if family == "merge_config" else "items"
        variants["overcautious"] = f"if not {field}: raise ValueError('empty')\n" + variants["robust"]
    task = root / split / task_id
    (task / "src").mkdir(parents=True, exist_ok=True)
    (task / "tests").mkdir(exist_ok=True)
    source = (spec.setup + "\n\n" if spec.setup else "") + function(name, args, bug)
    (task / "src" / "minilib.py").write_text(source, encoding="utf-8")
    (task / "issue.md").write_text(
        f"Repair {name} for {domain.replace('_', ' ')}.\n{contract}\n"
        f"Preserve the public signature ({args}) and leave tests unchanged.\n", encoding="utf-8")
    imports = "import pytest\nfrom minilib import " + name + "\n" + spec.setup + "\n\n"
    (task / "tests" / "test_visible.py").write_text(imports + test_text(name, examples[0], "reported_case"),
                                                    encoding="utf-8")
    hidden_dir = hidden / task_id
    hidden_dir.mkdir(parents=True, exist_ok=True)
    (hidden_dir / "test_hidden.py").write_text(imports + "\n".join(
        test_text(name, example, f"{spec.tag}_{i}") for i, example in enumerate(examples[1:], 1)),
        encoding="utf-8")
    write_json(task / "patches.json", {key: function(name, args, body) for key, body in variants.items()})
    meta = {"task_id": task_id, "family": family, "source_id": source_id, "split": split,
            "protected": protected, "edge_tags": [spec.tag], "function_name": name}
    write_json(task / "meta.json", meta)
    return {**meta, "sha256": tree_hash(task), "hidden_sha256": digest((hidden_dir / "test_hidden.py").read_bytes())}


def normalized_source(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    function_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef))
    function_node.name = "function"
    names = {arg.arg: f"arg{i}" for i, arg in enumerate(function_node.args.args + function_node.args.kwonlyargs)}
    for node in ast.walk(function_node):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store) and node.id not in names:
            names[node.id] = f"local{len(names)}"
    for node in ast.walk(function_node):
        if isinstance(node, ast.arg):
            node.arg = names[node.arg]
        elif isinstance(node, ast.Name):
            node.id = names.get(node.id, node.id)
    return ast.dump(tree)


def val_labels(rng):
    """Stratify the synthetic validation cohort for the decision examples."""
    template = ROOT / "agent_config"
    skill_path = template / "skills/README.md"
    fixed = {"skills/README.md": digest(skill_path.read_bytes()),
             "memory.jsonl": digest((template / "memory.jsonl").read_bytes()),
             "state.json": digest((template / "state.json").read_bytes())}
    configs = []
    for lesson in ("", LESSON, GENERAL, BLOAT, WEAK):
        text = BASE_PROMPT + (lesson + "\n" if lesson else "")
        configs.append((digest(canonical({**fixed, "system_prompt.md": digest(text)})),
                        text.strip() + "\n" + skill_path.read_text(encoding="utf-8").strip()))
    base_ready = {"paginate", "parse_ts", "round_money", "normalize_name", "merge_config"}
    focused = {"chunk", "moving_average"}
    for i in range(5):
        for family in FAMILIES:
            before = family in base_ready and i < 4
            good = before or (family in focused and i < 4) or (family == "parse_ts" and i == 4)
            good &= not (family == "normalize_name" and i == 3)
            broad = before or (family in focused and i < 4)
            broad &= not (family == "paginate" and i in {0, 1} or family == "merge_config" and i < 3)
            long = before or family in focused
            long &= not (family == "round_money" and i == 3)
            weak = before or (family in {"parse_ts", "merge_config"} and i == 4)
            wanted = (before, good, broad, long, weak)
            while True:
                label = f"{rng.getrandbits(40):010x}"
                task_id = f"val-{family.replace('_', '-')}-{label}"
                kinds = [patch_kind(family, task_id, config, 1, text) for config, text in configs]
                passes = tuple(kind == "robust" or (kind == "overcautious" and family in focused) for kind in kinds)
                if passes == wanted:
                    yield label
                    break


def generate(seed, out, hidden):
    rng = random.Random(seed)
    families = list(FAMILIES)
    order = ["chunk", "moving_average", "dedupe", "paginate", "parse_ts", "round_money", "normalize_name", "merge_config"]
    records = []
    normalized = set()
    ordinal = 0
    calibrated = val_labels(rng) if seed == 2311 else None
    for split, count in SPLITS.items():
        selected = ["parse_ts", "round_money", "normalize_name"] if split == "smoke" else (
            families * 5 if split == "val" else (order * 3)[:count])
        # Allocate a unique source before writing any variants.
        for i, family in enumerate(selected):
            ordinal += 1
            label = next(calibrated) if split == "val" and calibrated else f"{rng.getrandbits(40):010x}"
            task_id = f"{split}-{family.replace('_', '-')}-{label}"
            record = create_task(out, hidden, task_id, family, f"source-{ordinal:03d}", split,
                                 split == "val" and i < 8, ordinal, FAMILIES[family])
            signature = normalized_source(out / split / task_id / "src" / "minilib.py")
            if signature in normalized:
                raise ValueError("Nguồn trùng sau chuẩn hóa")
            normalized.add(signature)
            records.append(record)
    write_json(out / "index.json", {"seed": seed, "tasks": records})


def check(seed, out, hidden):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)
        generate(seed, path / "tasks", path / "hidden")
        current = read_json(out / "index.json")
        if current != read_json(path / "tasks" / "index.json"):
            raise ValueError("Chỉ mục khác dữ liệu sinh lại")
    for row in current["tasks"]:
        if tree_hash(out / row["split"] / row["task_id"]) != row["sha256"]:
            raise ValueError(f"Sai checksum: {row['task_id']}")
        if digest((hidden / row["task_id"] / "test_hidden.py").read_bytes()) != row["hidden_sha256"]:
            raise ValueError(f"Sai checksum bộ test: {row['task_id']}")
    for split in SPLITS:
        expected = {row["task_id"] for row in current["tasks"] if row["split"] == split}
        if {path.name for path in (out / split).iterdir()} != expected:
            raise ValueError(f"Tác vụ ngoài chỉ mục: {split}")


def main():
    parser = argparse.ArgumentParser(description="Sinh hoặc xác minh tác vụ")
    parser.add_argument("--seed", type=int, default=2311)
    parser.add_argument("--out", type=Path, default=ROOT / "tasks")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    hidden = ROOT / "evaluator" / "hidden" if args.out.resolve() == ROOT / "tasks" else args.out.parent / "evaluator" / "hidden"
    (check if args.check else generate)(args.seed, args.out, hidden)
    print("Checksum tác vụ khớp" if args.check else "Đã sinh tác vụ")


if __name__ == "__main__":
    main()
