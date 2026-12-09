"""S2: generate K=5 candidates, select the best on val, re-check on val_b, compare with the simulation."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, LabLLM, run_split, score  # noqa: E402
from starter.guard import check_candidate  # noqa: E402
from tools.lock import val_index  # noqa: E402
from tools.winners_curse import simulate  # noqa: E402

# Every lesson is written from tasks/dev/*/issue.md only.
LESSONS = {
    "k1_dedupe": "For dedupe tasks, keep the first occurrence of each item in encounter order and never sort the result. "
                 "Items can be lists, so compare with equality instead of relying on set() or hashing. "
                 "Apply reverse to the finished output and drop the configured sentinel value.",
    "k2_chunk": "For chunk tasks, keep the final partial batch and reject empty input and a nonpositive size.",
    "k3_moving_average": "For moving_average tasks, reject a nonpositive window and a window longer than the input, "
                         "including empty input, and return one mean per window position.",
    "k4_all_three": "For dedupe tasks keep the first occurrence of each item in encounter order, never sort, and allow list items. "
                    "For chunk tasks keep the final partial batch and reject empty input and a nonpositive size. "
                    "For moving_average tasks reject a nonpositive window and a window longer than the input.",
    "k5_generic": "Before answering, list the boundary cases in the issue and make sure the function handles every one of them.",
}


def main():
    base = ROOT / "versions/v0"
    spec = json.loads((ROOT / "MUTABLE.json").read_text(encoding="utf-8"))
    prompt = (base / "system_prompt.md").read_text(encoding="utf-8")
    llm = LabLLM(ROOT)
    cands = {}
    for name, lesson in LESSONS.items():
        out = ROOT / "candidates" / ("s2_" + name)
        if out.exists():
            shutil.rmtree(out)
        shutil.copytree(base, out)
        (out / "system_prompt.md").write_text(prompt + lesson + "\n", encoding="utf-8")
        verdict = check_candidate(base, out, spec, val_index())
        assert verdict.ok, (name, verdict.reason_codes)
        cands[name] = out
    val = {n: score(run_split("val", c, "s2-val", llm)) for n, c in cands.items()}
    # Selection rule fixed before looking at val_b: highest val passes, then fewer tokens, then lower index.
    order = list(LESSONS)
    chosen = min(order, key=lambda n: (-val[n]["passed"], val[n]["tokens_per_task"], order.index(n)))
    val_b_chosen = score(run_split("val_b", cands[chosen], "s2-valb", llm))
    val_b_base = score(run_split("val_b", base, "s2-valb-v0", llm))
    val_b_all = {n: score(run_split("val_b", c, "s2-valb-all", llm)) for n, c in cands.items()}
    val_v0 = score(run_split("val", base, "s2-val-v0", llm))
    sim = simulate()
    out = {"mode": llm.mode, "k": 5,
           "val_v0": val_v0, "val_scores": val,
           "selection_rule": "highest val passes; tie-break lower tokens_per_task, then lower index; fixed before val_b",
           "selected": chosen, "val_b_selected": val_b_chosen, "val_b_v0": val_b_base,
           "val_b_all_candidates": val_b_all,
           "val_pass_rate_selected": val[chosen]["passed"] / val[chosen]["total"],
           "val_b_pass_rate_selected": val_b_chosen["passed"] / val_b_chosen["total"],
           "val_minus_val_b_pp": 100 * (val[chosen]["passed"] / val[chosen]["total"]
                                       - val_b_chosen["passed"] / val_b_chosen["total"]),
           "simulation": sim}
    (ROOT / "results/s2_search.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("val_v0", "val_scores", "selected", "val_b_selected", "val_b_v0", "val_b_all_candidates", "simulation")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
