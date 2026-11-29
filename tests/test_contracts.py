from harness.contracts import ROOT, TraceRow, frozen_violations, read_json, validate_usage
from evaluate import check_row, score_document


def test_trace_row_schema():
    data = read_json(ROOT / "tests/fixtures/gate/accept.json")["base"][0]
    assert TraceRow.from_dict(data).to_dict() == data, "Trace phải serialize đầy đủ"


def test_gate_report_schema(tmp_path, monkeypatch):
    import run
    monkeypatch.setattr(run, "RESULTS", tmp_path)
    report = run.gate()
    assert report == read_json(tmp_path / "gate_report.json"), "Tệp gate phải khớp kết quả"
    assert report["decision"] == "ERROR" and report["exit_code"] == 2, "Thiếu lock phải trả ERROR"
    assert report["reasons"] and all(isinstance(reason, str) for reason in report["reasons"]), "Gate cần lý do"


def test_llm_usage_schema():
    assert validate_usage({"call_id": "id", "seed": 2311, "mode": "mock", "model": "x", "prompt_tokens": 2,
        "completion_tokens": 0, "cost_usd": "0.000000000", "cache_hit": False, "ts": "2026-11-29T00:00:00Z",
        "provider": "mock", "run_id": "run", "cache_key": "a" * 64}), "Schema usage thiếu trường"


def test_score_public_schema():
    checks = [check_row("R1", "clusters", 8, 8, "Đạt", "results/failure_clusters.json")]
    value = score_document(ROOT, "public", "mock", checks, [])
    assert value["lab"] == "t3d23" and value["d_max"] == 85 and value["d_points"] == 8, "Schema điểm sai"


def test_frozen_checksums():
    assert frozen_violations() == [], "Checksum tệp đóng băng phải khớp"
