"""Stretch helper (S1, S2): run one configuration on one task split."""
import argparse
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from harness.agent import run_task
from harness.contracts import ROOT, write_jsonl
from harness.llm import LabLLM


def main():
    parser = argparse.ArgumentParser(description="Đo một cấu hình trên một split ngoài đường core")
    parser.add_argument("--split", required=True, choices=("val", "val_b", "drift"))
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if (ROOT / "results/lock.json").exists():
        print("Lưu ý: lượt đo ghi thêm vào results/llm_usage.jsonl. Chạy trong bản sao workspace.", file=sys.stderr)
    llm = LabLLM(ROOT)
    run_id = f"stretch-{args.split}-{uuid.uuid4().hex}"
    rows = [run_task(path, args.config.resolve(), args.config.name, llm, run_id)
            for path in sorted((ROOT / "tasks" / args.split).iterdir()) if path.is_dir()]
    write_jsonl(args.out, rows)
    print(f"{args.config.name} {args.split} đạt {sum(row['passed'] for row in rows)}/{len(rows)}")


if __name__ == "__main__":
    main()
