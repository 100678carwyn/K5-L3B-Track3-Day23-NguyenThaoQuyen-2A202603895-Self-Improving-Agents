import pytest

from tools.drift_series import alerts, reliability
from tools.winners_curse import simulate

pytestmark = pytest.mark.stretch


def test_selection_optimism():
    assert simulate(trials=1000)["mean_best"] > .65, "Chọn nhiều ứng viên làm tăng kết quả quan sát"


def test_drift_and_reliability():
    assert [row["alert"] for row in alerts()] == [False, False, True, True], "Cảnh báo sai tuần"
    assert reliability([[True, False, True], [True, True, True]]) == {"pass_at_k": 1, "pass_all_k": .5}, "Độ tin cậy sai"
