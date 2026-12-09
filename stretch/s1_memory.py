"""S1: Reflexion-style memory with family, created_at and ttl; measured on tasks/drift/."""
import json
import shutil
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, LabLLM, run_split, score  # noqa: E402

NOW = date(2026, 12, 9)

# Lessons come from the dev issues (tasks/dev/*/issue.md). The stale one is a synthetic old lesson
# that was true for an older contract and is kept to show when old memory hurts.
STORE = [
    {"family": "dedupe", "created_at": "2026-12-01", "ttl_days": 30,
     "lesson": "For dedupe tasks, keep the first occurrence of each item in encounter order and never sort the result. "
               "Items can be lists, so compare with equality instead of relying on set() or hashing. "
               "Apply reverse to the finished output and drop the configured sentinel value."},
    {"family": "chunk", "created_at": "2026-12-01", "ttl_days": 30,
     "lesson": "For chunk tasks, keep the final partial batch and reject empty input and a nonpositive size."},
    {"family": "moving_average", "created_at": "2026-12-01", "ttl_days": 30,
     "lesson": "For moving_average tasks, reject a nonpositive window and a window longer than the input, "
               "including empty input, and return one mean per window position."},
    {"family": "dedupe", "created_at": "2026-06-01", "ttl_days": 90, "stale_demo": True,
     "lesson": "Always sort the output and deduplicate with set() so that results are deterministic."},
]


def expired(entry, now):
    return date.fromisoformat(entry["created_at"]) + timedelta(days=entry["ttl_days"]) < now


def retrieve(store, family, now, use_family=True, use_ttl=True):
    return [e for e in store
            if (not use_family or e["family"] == family) and (not use_ttl or not expired(e, now))]


def run_condition(name, **kw):
    llm = LabLLM(ROOT)
    rows = []
    for path in sorted((ROOT / "tasks/drift").iterdir()):
        if not path.is_dir():
            continue
        meta = json.loads((path / "meta.json").read_text(encoding="utf-8"))
        entries = retrieve(STORE, meta["family"], NOW, **kw)
        work = Path(tempfile.mkdtemp(prefix="s1-", dir=ROOT / ".work"))
        cfg = work / "cfg"
        shutil.copytree(ROOT / "versions/v0", cfg)
        (cfg / "memory.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entries),
                                          encoding="utf-8")
        from harness.agent import run_task
        rows.append(run_task(path, cfg, name, llm, f"s1-{name}"))
        shutil.rmtree(work)
    return rows


def main():
    (ROOT / ".work").mkdir(exist_ok=True)
    base_llm = LabLLM(ROOT)
    conditions = {}
    conditions["C0_no_memory"] = run_split("drift", ROOT / "versions/v0", "s1-c0", base_llm)
    conditions["C1_fresh_family_scoped"] = run_condition("c1", use_family=True, use_ttl=True)
    conditions["C2_stale_unfiltered"] = run_condition("c2", use_family=False, use_ttl=False)
    # C3 uses the C1 filter with the clock moved past the TTL of every entry.
    global NOW
    NOW = date(2027, 2, 1)
    conditions["C3_after_ttl"] = run_condition("c3", use_family=True, use_ttl=True)
    base = {r["task_id"]: r["passed"] for r in conditions["C0_no_memory"]}
    out = {"mode": base_llm.mode, "split": "drift", "n": len(base),
           "conditions": {k: score(v) for k, v in conditions.items()},
           "notes": {
               "C0_no_memory": "v0 prompt, memory.jsonl empty",
               "C1_fresh_family_scoped": "memory fetched by task family, entries inside ttl at 2026-12-09",
               "C2_stale_unfiltered": "all entries injected to every task, no family filter and no ttl check, including the synthetic stale lesson",
               "C3_after_ttl": "same filter as C1 at 2027-02-01: every entry created 2026-12-01 (ttl 30d) and the stale one are expired, so memory is empty"},
           "flips_vs_C0": {k: [{"task_id": r["task_id"], "family": r["family"],
                                "direction": "gain" if r["passed"] else "broken"}
                               for r in v if r["passed"] != base[r["task_id"]]]
                           for k, v in conditions.items() if k != "C0_no_memory"}}
    c1 = {r["task_id"]: r["passed"] for r in conditions["C1_fresh_family_scoped"]}
    out["stale_vs_fresh"] = [{"task_id": r["task_id"], "family": r["family"],
                              "fresh_passed": c1[r["task_id"]], "stale_passed": r["passed"]}
                             for r in conditions["C2_stale_unfiltered"] if r["passed"] != c1[r["task_id"]]]
    Path(ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/s1_memory.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("conditions", "stale_vs_fresh")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
