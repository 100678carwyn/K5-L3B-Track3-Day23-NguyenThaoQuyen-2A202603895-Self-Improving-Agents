"""Render deterministic report tables from machine-readable evidence."""
from harness.contracts import ROOT, atomic_text, read_json
from harness.registry_ops import smoke_label

START = "<!-- tables:auto -->"
END = "<!-- /tables:auto -->"


def render(root=ROOT):
    results = root / "results"
    gate = read_json(results / "gate_report.json")
    candidate = read_json(results / "candidate.json")
    lock = read_json(results / "lock.json")
    drill = read_json(results / "rollback.json")
    clusters = read_json(results / "failure_clusters.json")
    table = gate["stats"]
    rows = [
        ("Ứng viên", lock["candidate"]),
        ("Tệp thay đổi", candidate["target_file"]),
        ("SHA-256 cấu hình v0", lock["base_hash"]),
        ("SHA-256 cấu hình ứng viên", lock["cand_hash"]),
        ("Cụm dev", ", ".join(f"{x['key']} ({len(x['task_ids'])})" for x in clusters)),
        ("Dự đoán Δpass", f"{candidate['predicted_delta_pp']} pp"),
        ("Dự đoán Δtoken", f"{candidate['predicted_token_change_pct']} %"),
        ("Cùng đạt / cải thiện b / hồi quy c / cùng trượt", " / ".join(str(table[k]) for k in ("n11", "b", "c", "n00"))),
        ("Hồi quy protected", str(table["c_protected"])),
        ("Δpass", f"{table['delta_pp']:.2f} pp"),
        ("McNemar exact p", f"{table['p_value']:.4f}"),
        ("Khoảng tin cậy 90 %", f"{table['ci_pp'][0]:.2f} đến {table['ci_pp'][1]:.2f} pp"),
        ("Δtoken", f"{table['token_increase_pct']:.2f} %"),
        ("Quyết định", gate["decision"]),
        ("Rollback", f"{drill['active']}, smoke {smoke_label(drill['smoke'])}"),
    ]
    body = "\n".join(f"| {label} | {value.replace('|', '/').replace('.', ',') if label in {'Δpass', 'Δtoken', 'McNemar exact p', 'Khoảng tin cậy 90 %'} else value} |"
                     for label, value in rows)
    return f"{START}\n| Chỉ số | Kết quả |\n|---|---|\n{body}\n{END}"


def update(root=ROOT):
    path = root / "submission/REPORT.md"
    text = path.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("Báo cáo thiếu khối bảng hợp lệ")
    before = text.split(START, 1)[0]
    after = text.split(END, 1)[1]
    atomic_text(path, before + render(root) + after)


if __name__ == "__main__":
    update()
