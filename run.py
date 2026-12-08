"""Single command-line entry point for the improvement workflow."""
import argparse
import importlib.metadata
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from dataclasses import asdict
from pathlib import Path

from harness import registry_ops
from harness.agent import run_task
from harness.contracts import (ROOT, TraceRow, atomic_text, canonical, digest, file_hash, frozen_violations,
                               read_json, read_jsonl, tree_hash, write_json, write_jsonl)
from harness.llm import LabLLM, env_file
from harness.llm_client import LLMError
from harness.llm_mock import reflect
from harness.proposals import load_idea
from tools import lock as candidate_lock, prereg, render_report_tables

RESULTS = ROOT / "results"
RUNS = RESULTS / "runs"
PYTEST_MARKER = "not docker and not live and not gpu"


def run_split(split, version, candidate=None, paired=False):
    llm = LabLLM(ROOT)
    index = [row for row in read_json(ROOT / "tasks/index.json")["tasks"] if row["split"] == split]
    root = ROOT / "tasks" / split
    base = ROOT / "versions/v0"
    lock_path = RESULTS / "lock.json"
    lock_hash = ""
    second = None
    if version == "v1" or paired:
        locked = candidate_lock.verify(ROOT, lock_path, candidate)
        lock_hash = file_hash(lock_path)
        second = candidate_lock.candidate_path(ROOT, locked["candidate"])
    if split == "val":
        # Invalidate artifacts only after the requested lock has been verified.
        # A failed retry cannot publish a decision based on an earlier pair.
        (RUNS / "v0-val.jsonl").unlink(missing_ok=True)
        if paired:
            (RUNS / "v1-val.jsonl").unlink(missing_ok=True)
        (RESULTS / "gate_report.json").unlink(missing_ok=True)
    output = {"v0": [], "v1": []}
    evaluator_hash = tree_hash(ROOT / "evaluator")
    budget_hash = file_hash(ROOT / "budget.json")
    run_id = split + "-" + uuid.uuid4().hex
    for i, item in enumerate(sorted(index, key=lambda row: row["task_id"])):
        task_id = item["task_id"]
        pairs = [("v0", base), ("v1", second)] if paired else [(version, base if version == "v0" else second)]
        if paired and i % 2:
            pairs.reverse()
        for j, (label, config) in enumerate(pairs):
            output[label].append(run_task(root / task_id, config, label, llm, run_id, task_hash=item["sha256"],
                                          evaluator_hash=evaluator_hash, budget_hash=budget_hash,
                                          lock_hash=lock_hash, pair_order=i * len(pairs) + j))
    for label, rows in output.items():
        if rows:
            write_jsonl(RUNS / f"{label}-{split}.jsonl", rows)
            print(f"{label} {split} đạt {sum(row['passed'] for row in rows)}/{len(rows)}")
    return output


def analyze():
    from starter.analyze import cluster_failures, load_dev_trace
    target = RESULTS / "failure_clusters.json"
    previous = {row["key"]: row["hypothesis"] for row in read_json(target)} if target.exists() else {}
    clusters = [asdict(cluster) for cluster in cluster_failures(load_dev_trace(str(RUNS / "v0-dev.jsonl")))]
    for cluster in clusters:
        cluster["hypothesis"] = previous.get(cluster["key"], cluster["hypothesis"])
    write_json(target, clusters)
    print(f"Số cụm dev {len(clusters)}")
    if not clusters:
        print("Không có cụm đủ 3 tác vụ. Dùng trace dev ở mode mock cho đường core, xem docs/TROUBLESHOOTING.md")


def propose(direction=None):
    from starter.propose import build_reflection_prompt, make_candidate, parse_proposal
    if (RESULTS / "lock.json").exists():
        raise ValueError("Phiên bản đã khóa")
    base = ROOT / "versions/v0"
    clusters = read_json(RESULTS / "failure_clusters.json")
    messages = build_reflection_prompt(clusters, base)
    llm = LabLLM(ROOT)
    idea, context = None, None
    if llm.mode == "mock":
        if direction is None:
            idea = load_idea(ROOT / "submission/idea.json", clusters)
        # The idea is not part of the messages, so it must be part of the cache identity.
        context = digest(canonical({"direction": direction, "idea": idea}))
    response, _ = llm.call(
        messages, "propose-" + uuid.uuid4().hex,
        lambda: reflect(json.loads(messages[-1]["content"])["cards"],
                        (base / "system_prompt.md").read_text(encoding="utf-8"), direction, idea),
        cache_context=context,
    )
    # Live models often wrap the JSON object in one Markdown fence; the learner parser stays strict.
    fenced = re.fullmatch(r"\s*```(?:json)?[ \t]*\r?\n(.*?)\r?\n```\s*", response, re.DOTALL)
    make_candidate(parse_proposal(fenced[1] if fenced else response), base, ROOT / "candidates/v1")


def use_example():
    from dataclasses import asdict
    from starter.propose import Proposal
    base = ROOT / "versions/v0/system_prompt.md"
    candidate = ROOT / "candidates/example_v1/system_prompt.md"
    import difflib
    diff = "".join(difflib.unified_diff(base.read_text(encoding="utf-8").splitlines(True),
                                        candidate.read_text(encoding="utf-8").splitlines(True),
                                        "a/system_prompt.md", "b/system_prompt.md"))
    atomic_text(ROOT / "candidates/v1.diff", diff)
    data = Proposal("edit_prompt", "system_prompt.md", candidate.read_text(encoding="utf-8"),
                    "chunk:edge_empty", "Giữ hợp đồng theo từng họ", 15, 8)
    write_json(RESULTS / "candidate.json", {**asdict(data), "used_example": True, "edited_by_human": False})


def calculate_gate(base, cand, locked, thresholds):
    from starter.gate import EvidenceError, check_integrity, decide, mcnemar_exact, paired_bootstrap_ci, paired_table
    check_integrity(base, cand, locked)
    n = len(base)
    protected = {task_id for task_id, row in locked["tasks"].items() if row["protected"]}
    table = paired_table(base, cand, protected)
    total0, total1 = (sum(row["usage"]["prompt_tokens"] + row["usage"]["completion_tokens"] for row in rows)
                      for rows in (base, cand))
    if total0 == 0 and total1 != 0:
        raise EvidenceError("Mẫu số token bằng 0")
    table.update({
        "n": n, "delta_pp": 100 * (table["b"] - table["c"]) / n, "critical": sum(row["critical"] for row in cand),
        "p_value": mcnemar_exact(table["b"], table["c"]), "ci_pp": list(paired_bootstrap_ci(base, cand)),
        "base_tokens_per_task": total0 / n, "cand_tokens_per_task": total1 / n,
        "token_increase_pct": 100 * (total1 - total0) / total0 if total0 else 0.0,
    })
    decision, reasons = decide(table, thresholds)
    return {"decision": decision, "exit_code": 0 if decision == "ACCEPT" else 1, "reasons": reasons, "stats": table,
            **{key: locked[key] for key in ("lock_hash", "base_hash", "cand_hash", "prereg_hash") if key in locked}}


def gate(base=None, cand=None, write=True):
    try:
        locked = candidate_lock.verify(ROOT)
        locked["lock_hash"] = file_hash(RESULTS / "lock.json")
        report = calculate_gate(read_jsonl(base or RUNS / "v0-val.jsonl"), read_jsonl(cand or RUNS / "v1-val.jsonl"),
                                locked, prereg.verify(ROOT))
    except (OSError, json.JSONDecodeError):
        report = {"decision": "ERROR", "exit_code": 2, "reasons": ["Thiếu hoặc không đọc được tệp bằng chứng"]}
    except (ValueError, KeyError, TypeError, NotImplementedError) as exc:
        report = {"decision": "ERROR", "exit_code": 2, "reasons": [str(exc)]}
    if write:
        write_json(RESULTS / "gate_report.json", report)
        print(report["decision"] + " · " + " · ".join(report["reasons"]))
    return report


def rollback_drill():
    from starter.registry import rollback
    work = ROOT / ".work"
    work.mkdir(exist_ok=True)
    registry = work / "drill-registry"
    if registry.exists():
        shutil.rmtree(registry)
    shutil.copytree(ROOT / "versions", registry)
    if not (registry / "v1").exists():
        locked = candidate_lock.verify(ROOT)
        candidate = candidate_lock.candidate_path(ROOT, locked["candidate"])
        shutil.copytree(candidate, registry / "v1")
        state = read_json(registry / "v1/state.json")
        state["memory_sha256"] = file_hash(registry / "v1/memory.jsonl")
        write_json(registry / "v1/state.json", state)
    write_json(registry / "v1.sha256.json", {"snapshot_hash": tree_hash(registry / "v1")})
    atomic_text(registry / "ACTIVE", "v1\n")
    outcome = rollback("v0", registry)
    shutil.copytree(ROOT / "tests/fixtures/drill_incompatible", registry / "v2")
    write_json(registry / "v2.sha256.json", {"snapshot_hash": tree_hash(registry / "v2")})
    try:
        rollback("v2", registry)
    except registry_ops.ReleaseBlocked:
        outcome["incompatible_blocked"] = (registry / "ACTIVE").read_text().strip() == "v0"
    else:
        outcome["incompatible_blocked"] = False
    if (ROOT / "versions/ACTIVE").read_text().strip() != "v0":
        rollback("v0", ROOT / "versions")
    write_json(RESULTS / "rollback.json", outcome)
    return 0 if outcome["incompatible_blocked"] else 1


def export_cache():
    target = RESULTS / "llm_cache"
    target.mkdir(parents=True, exist_ok=True)
    for key in {row["cache_key"] for row in read_jsonl(RESULTS / "llm_usage.jsonl")}:
        if not re.fullmatch(r"[a-f0-9]{64}", key):
            raise ValueError("Khóa cache không hợp lệ")
        source = ROOT / ".cache/llm" / f"{key}.json"
        entry = read_json(source)
        allowed = {"model", "mode", "provider", "cache_key", "response"}
        if set(entry) != allowed or entry["cache_key"] != key or contains_secret(entry["response"]):
            raise ValueError("Cache chứa nội dung không hợp lệ")
        write_json(target / source.name, entry)


def contains_secret(text):
    known = [os.environ.get(name, "") for name in ("OPENROUTER_API_KEY", "LLM_API_KEY")]
    return bool(re.search(r"sk-(?:or-v1-)?[A-Za-z0-9_-]{20,}|(?im:^Authorization\s*:\s*Bearer\s+\S+)", text)
                or any(len(key) >= 8 and key in text for key in known))


def secret_paths():
    locations = [ROOT / ".env", ROOT / "PREREG.json"]
    for dirname in ("starter", "candidates", "submission", "results"):
        locations.extend((ROOT / dirname).rglob("*"))
    return [path.relative_to(ROOT).as_posix() for path in locations if path.is_file() and not path.is_symlink()
            and "__pycache__" not in path.parts and contains_secret(path.read_text(encoding="utf-8", errors="replace"))]


def preflight(as_json=False):
    from tools.gen_tasks import check
    try:
        check(2311, ROOT / "tasks", ROOT / "evaluator/hidden")
        data_ok = True
    except (OSError, ValueError):
        data_ok = False
    mode = LabLLM(ROOT).mode
    values = env_file(ROOT / ".env")
    no_key = mode != "mock" or not any(values.get(key) for key in ("OPENROUTER_API_KEY", "LLM_API_KEY"))
    RESULTS.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=RESULTS):
        writable = True
    try:
        pytest_ok = importlib.metadata.version("pytest") == "8.4.2"
    except importlib.metadata.PackageNotFoundError:
        pytest_ok = False
    states = {"frozen_ok": not frozen_violations(), "python_ok": (3, 11) <= sys.version_info[:2] < (3, 14),
              "pytest_ok": pytest_ok, "task_hashes_ok": data_ok,
              "writable": writable, "mock_env_ok": no_key}
    data = {**states, "llm_mode": mode, "network_calls": 0, "python_version": sys.version.split()[0],
            "ok": all(states.values())}
    write_json(RESULTS / "preflight.json", data)
    print(json.dumps(data, ensure_ascii=False) if as_json else ("ĐẠT preflight" if data["ok"] else "CHƯA ĐẠT preflight"))
    return 0 if data["ok"] else 1


def init_report():
    defaults = {
        "REPORT.md": "# Báo cáo quyết định\n\n_(điền)_\n\n<!-- tables:auto -->\n<!-- /tables:auto -->\n",
        "REFLECTION.md": "# Phản tư\n\n_(điền)_\n",
    }
    for name, default in defaults.items():
        target = ROOT / "submission" / name
        template = ROOT / "templates" / name.replace(".md", "_TEMPLATE.md")
        if not target.exists():
            atomic_text(target, template.read_text(encoding="utf-8") if template.exists() else default)
    idea = ROOT / "submission/idea.json"
    if not idea.exists():
        atomic_text(idea, (ROOT / "templates/IDEA_TEMPLATE.json").read_text(encoding="utf-8"))


def submit_check():
    expected = ("preflight.json", "failure_clusters.json", "candidate.json", "lock.json", "gate_report.json",
                "rollback.json", "FREEZE.json", "llm_usage.jsonl", "runs/v0-dev.jsonl", "runs/v0-val.jsonl", "runs/v1-val.jsonl")
    flaws = frozen_violations() + [name for name in expected if not (RESULTS / name).is_file()] + secret_paths()
    try:
        report = (ROOT / "submission/REPORT.md").read_text(encoding="utf-8")
        reflection = (ROOT / "submission/REFLECTION.md").read_text(encoding="utf-8")
        if "_(điền)_" in report + reflection or render_report_tables.render() not in report:
            flaws.append("Phần báo cáo cần được hoàn thiện hoặc sinh lại")
        prereg.verify(ROOT)
        if gate(write=False) != read_json(RESULTS / "gate_report.json"):
            flaws.append("Quyết định đã lưu khác kết quả chạy lại")
    except (OSError, ValueError, KeyError) as exc:
        flaws.append(str(exc))
    if flaws:
        print("CHƯA ĐẠT · " + " · ".join(flaws))
        return 1
    print("SẴN SÀNG NỘP (không phải điểm chính thức)")
    return 0


def check(checkpoint):
    names = {0: "test_env.py", 1: "test_cp1_analyze.py", 2: "test_cp2_guard.py",
             3: "test_cp3_propose.py", 4: "test_cp4_gate.py", 5: "test_cp5_registry.py"}
    if checkpoint == 6:
        return submit_check()
    if checkpoint == 0:
        if preflight():
            return 1
        rows = run_split("dev", "v0")["v0"]
        if len(rows) != 20:
            return 1
        for row in rows:
            TraceRow.from_dict(row)
    if checkpoint == 2 and (ROOT / "PREREG.json").exists():
        prereg.verify(ROOT)
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", f"tests/{names[checkpoint]}"], cwd=ROOT)
    if result.returncode:
        print("CHƯA ĐẠT · Xem hợp đồng và hàm của checkpoint")
        return 1
    missing = missing_artifact(checkpoint)
    print(f"CHƯA ĐẠT · {missing}" if missing else "ĐẠT")
    return int(missing is not None)


def missing_artifact(checkpoint):
    """Run evidence which a checkpoint needs in addition to its unit tests."""
    try:
        if checkpoint == 1:
            clusters = read_json(RESULTS / "failure_clusters.json")
            if not clusters or not any(row["hypothesis"].strip() for row in clusters):
                return "results/failure_clusters.json cần ít nhất một cụm đã điền hypothesis (chạy analyze rồi điền)"
        if checkpoint == 4:
            report = read_json(RESULTS / "gate_report.json")
            if report.get("exit_code") not in (0, 1) or report["stats"]["n"] != 40:
                return "results/gate_report.json cần quyết định ACCEPT hoặc REJECT trên 40 cặp (chạy val rồi gate)"
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return ("Thiếu hoặc sai results/failure_clusters.json" if checkpoint == 1
                else "Thiếu results/gate_report.json hợp lệ (chạy val --version v1 rồi gate)")
    return None


def compose_command():
    values = {**env_file(ROOT / ".env"), **os.environ}
    project = values.get("COMPOSE_PROJECT_NAME") or "t3d23"
    if project != "t3d23" and not re.fullmatch(r"vin-t3d23-[a-z0-9-]+", project):
        raise ValueError("Compose project ngoài phạm vi lab")
    return ["docker", "compose", "-p", project, "-f", str(ROOT / "compose.yaml"), "--profile", "sandbox"]


def sandbox_docker(path):
    payload = Path(path).read_bytes() if path else sys.stdin.buffer.read()
    result = subprocess.run([*compose_command(), "run", "--rm", "-T", "sandbox"], input=payload,
                            capture_output=True, cwd=ROOT)
    # A first run builds the image and writes build progress to stdout before the JSON result line.
    lines = result.stdout.decode("utf-8", "replace").strip().splitlines()
    if result.returncode or not lines:
        sys.stderr.write(result.stderr.decode("utf-8", "replace")[-2000:])
        raise ValueError("Sandbox Docker không chạy được")
    data = json.loads(lines[-1])
    reference = subprocess.run([sys.executable, "-m", "harness.sandbox"], input=payload, capture_output=True, cwd=ROOT)
    if reference.returncode:
        raise ValueError("Sandbox subprocess không chạy được")
    local = json.loads(reference.stdout.decode("utf-8").strip().splitlines()[-1])
    data = {**data, "subprocess": local,
            "match": all(data.get(key) == local.get(key) for key in ("passed", "timed_out", "error"))}
    write_json(RESULTS / "s5_sandbox.json", data)
    print(json.dumps(data, ensure_ascii=False))
    return 0


def all_steps(name):
    if preflight():
        return 1
    init_report()
    run_split("dev", "v0")
    analyze()
    prereg.lock(ROOT)
    if not (RESULTS / "lock.json").exists():
        if name == "example_v1":
            use_example()
        elif not (ROOT / "candidates/v1").exists():
            propose()
        candidate_lock.lock(name, ROOT)
    run_split("val", "v1", name, paired=True)
    decision = gate()
    if decision["exit_code"] == 2:
        return 2
    if rollback_drill():
        return 1
    registry_ops.freeze(RESULTS / "FREEZE.json")
    export_cache()
    render_report_tables.update()
    return 0


def make_parser():
    parser = argparse.ArgumentParser(description="Điều khiển pipeline cải thiện agent")
    parser.add_argument("--dry-run", action="store_true")
    subs = parser.add_subparsers(dest="command", required=True)
    for cmd in ("preflight", "check", "test", "all", "init-report", "submit-check", "clean", "dev", "analyze",
                "propose", "lock", "prereg", "val", "gate", "release", "rollback-drill", "freeze", "report-tables",
                "export-cache", "sandbox-docker", "up", "down", "status"):
        sub = subs.add_parser(cmd)
        sub.add_argument("--dry-run", action="store_true", default=argparse.SUPPRESS)
        if cmd == "preflight":
            sub.add_argument("--json", action="store_true")
        if cmd == "check":
            sub.add_argument("checkpoint", choices=[f"CP{i}" for i in range(7)])
        if cmd == "test":
            sub.add_argument("--include-todo", action="store_true", help="Chạy thêm kiểm thử phần học viên")
        if cmd in {"all", "lock", "val", "dev"}:
            sub.add_argument("--candidate", default="v1" if cmd in {"all", "lock"} else None)
        if cmd in {"val", "dev", "release"}:
            sub.add_argument("--version", choices=("v1",) if cmd == "release" else ("v0", "v1"),
                             default="v1" if cmd == "release" else "v0")
        if cmd == "propose":
            sub.add_argument("--direction", choices=("focused", "overgeneral", "weak"))
        if cmd == "prereg":
            sub.add_argument("action", choices=("lock", "verify"))
        if cmd == "gate":
            sub.add_argument("--base", type=Path)
            sub.add_argument("--cand", type=Path)
        if cmd == "release":
            sub.add_argument("--approve", action="store_true")
        if cmd == "sandbox-docker":
            sub.add_argument("--input")
    return parser


def main(argv=None):
    args = make_parser().parse_args(argv)
    cmd = args.command
    try:
        if args.dry_run:
            calls = {"all": 310, "dev": 60, "val": 240, "propose": 1, "release": 9, "rollback-drill": 18}.get(cmd, 0)
            mode = LabLLM(ROOT).mode
            print(json.dumps({"llm_mode": mode, "max_calls_estimate": calls,
                              "cost_usd_estimate": round(calls * 2600 * .3 / 1_000_000, 6) if mode == "live" else 0}))
            return 0
        if cmd == "preflight":
            return preflight(args.json)
        if cmd == "check":
            return check(int(args.checkpoint[2:]))
        if cmd == "test":
            marker = PYTEST_MARKER if args.include_todo else "not todo and " + PYTEST_MARKER
            return subprocess.call([sys.executable, "-m", "pytest", "-m", marker], cwd=ROOT)
        if cmd == "all":
            return all_steps(args.candidate)
        if cmd == "init-report":
            init_report()
        elif cmd == "submit-check":
            return submit_check()
        elif cmd == "clean":
            for name in (".work", "runs", ".cache"):
                if (ROOT / name).is_dir():
                    shutil.rmtree(ROOT / name)
        elif cmd in {"dev", "val"}:
            run_split(cmd, args.version, args.candidate, paired=cmd == "val" and args.version == "v1")
        elif cmd == "analyze":
            analyze()
        elif cmd == "propose":
            propose(args.direction)
        elif cmd == "lock":
            if args.candidate == "example_v1" and not (RESULTS / "candidate.json").exists():
                use_example()
            candidate_lock.lock(args.candidate, ROOT)
        elif cmd == "prereg":
            getattr(prereg, args.action)(ROOT)
        elif cmd == "gate":
            return gate(args.base, args.cand)["exit_code"]
        elif cmd == "release":
            from starter.registry import release
            if not args.approve or gate(write=False) != read_json(RESULTS / "gate_report.json"):
                raise registry_ops.ReleaseBlocked("Cần duyệt và quyết định phải tái tạo được")
            write_json(RESULTS / "release.json", release(args.version, RESULTS / "gate_report.json",
                                                          RESULTS / "lock.json", args.approve))
        elif cmd == "rollback-drill":
            return rollback_drill()
        elif cmd == "freeze":
            registry_ops.freeze(RESULTS / "FREEZE.json")
        elif cmd == "report-tables":
            render_report_tables.update()
        elif cmd == "export-cache":
            export_cache()
        elif cmd == "sandbox-docker":
            return sandbox_docker(args.input)
        elif cmd in {"up", "down", "status"}:
            action = {"up": ["create", "sandbox"], "down": ["down", "-v"], "status": ["ps", "-a"]}[cmd]
            return int(subprocess.call([*compose_command(), *action], cwd=ROOT) != 0)
    except (OSError, ValueError, KeyError, LLMError, NotImplementedError, importlib.metadata.PackageNotFoundError) as exc:
        message = (f"Thiếu {exc.filename}. Hoàn thành mốc trước theo docs/GUIDE.md"
                   if isinstance(exc, FileNotFoundError) and exc.filename else exc)
        print(f"CHƯA ĐẠT · {message}", file=sys.stderr)
        return 2 if cmd in {"gate", "val", "release", "lock", "check"} else 1
    return 0


if __name__ == "__main__":
    import os as _os, subprocess as _subprocess, sys as _sys

    # Windows defaults to a legacy code page; restart in UTF-8 mode so Vietnamese text prints and loads.
    if _sys.platform == "win32" and not _sys.flags.utf8_mode:
        _os.environ["PYTHONUTF8"] = "1"
        raise SystemExit(_subprocess.call([_sys.executable, "-X", "utf8", *_sys.argv]))

if __name__ == "__main__":
    sys.exit(main())
