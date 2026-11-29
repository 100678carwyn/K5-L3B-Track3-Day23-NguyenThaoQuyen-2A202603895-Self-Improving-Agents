import pytest

from harness.contracts import is_hash, validate_usage
from harness.llm_client import BudgetExceeded, Client, LLMError, cache_key

LIMITS = {"max_calls": 3, "max_total_tokens": 2000, "max_retries": 0, "http_timeout_s": 1}
MESSAGES = [{"role": "user", "content": "Review code"}]
PARAMS = {"temperature": 0, "max_tokens": 10}


def test_budget_exceeded_raises(tmp_path):
    client = Client(tmp_path, {**LIMITS, "max_calls": 0}, "mock", 0)
    with pytest.raises(BudgetExceeded):
        client.complete("model", MESSAGES, PARAMS, "r", lambda: "text")


def test_max_usd_stops(tmp_path):
    client = Client(tmp_path, LIMITS, "live", .001, {"model": (.02, .03)})
    with pytest.raises(BudgetExceeded):
        client.complete("model", MESSAGES, PARAMS, "r")


def test_cache_key_sha256():
    assert is_hash(cache_key("model", MESSAGES, PARAMS)), "Khóa cache sai định dạng"
    assert cache_key("model", MESSAGES, PARAMS) != cache_key("other", MESSAGES, PARAMS), "Model phải đổi khóa"


def test_cache_hit_no_tokens(tmp_path):
    Client(tmp_path, LIMITS, "mock", 0).complete("model", MESSAGES, PARAMS, "r", lambda: "text")
    text, row = Client(tmp_path, LIMITS, "replay", 0).complete("model", MESSAGES, PARAMS, "r")
    assert (text, row["cache_hit"], row["prompt_tokens"], row["completion_tokens"]) == ("text", True, 0, 0), "Replay phải dùng cache với 0 token"


def test_replay_missing_cache_errors(tmp_path):
    with pytest.raises(LLMError, match="Thiếu cache"):
        Client(tmp_path, LIMITS, "replay", 0).complete("model", MESSAGES, PARAMS, "r")


def test_mock_usage_mode_mock(tmp_path):
    _, row = Client(tmp_path, LIMITS, "mock", 0).complete("model", MESSAGES, PARAMS, "r", lambda: "text")
    assert validate_usage(row) and row["mode"] == "mock" and float(row["cost_usd"]) == 0, "Usage mock phải có chi phí bằng 0"
