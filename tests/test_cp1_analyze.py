import pytest

from harness.contracts import ROOT

pytestmark = pytest.mark.todo
FIXTURES = ROOT / "tests/fixtures/traces"


def test_clusters_from_fixture():
    from starter.analyze import cluster_failures, load_dev_trace
    rows = load_dev_trace(str(FIXTURES / "dev.jsonl"))
    assert [item.key for item in cluster_failures(rows)] == ["chunk:edge_empty"], "Sai khóa cụm lỗi"


def test_min_size_filter():
    from starter.analyze import cluster_failures, load_dev_trace
    assert cluster_failures(load_dev_trace(str(FIXTURES / "dev.jsonl")), 4) == [], "Cần lọc theo số tác vụ"


def test_rejects_val_split():
    from starter.analyze import SplitError, load_dev_trace
    with pytest.raises(SplitError):
        load_dev_trace(str(FIXTURES / "val.jsonl"))


def test_evidence_has_events():
    from starter.analyze import cluster_failures, load_dev_trace
    data = load_dev_trace(str(FIXTURES / "dev.jsonl"))
    cluster = cluster_failures(data)[0]
    true_events = {(row["task_id"], event["suite"]) for row in data for event in row["events"]}
    assert len(cluster.evidence) >= 2 and all(
        (item["task_id"], item["event"]["suite"]) in true_events for item in cluster.evidence), "Cần event trace thật"
