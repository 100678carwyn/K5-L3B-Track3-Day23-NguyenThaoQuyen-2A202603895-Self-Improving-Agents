# vendored from _shared/llm_client.py v0.1.0 sha256=4e413284daee7c095e1c8a529854ce647ce3319ff38f6847932bf9e8f60ab501
"""Minimal OpenAI-compatible transport, replay cache, and usage accounting."""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from decimal import Decimal, ROUND_HALF_EVEN

from .contracts import MODES, canonical, digest, read_json, read_jsonl, utc_now, write_json


class LLMError(RuntimeError):
    pass


class ProviderError(LLMError):
    def __init__(self, status):
        self.status = status
        super().__init__(f"Nhà cung cấp trả mã HTTP {status}")


class BudgetExceeded(LLMError):
    pass


def cache_key(model, messages, params):
    return digest(canonical({"model": model, "messages": messages, "params": params}))


class Client:
    def __init__(self, root, limits, mode, max_usd, prices=None):
        if mode not in MODES:
            raise LLMError("LLM_MODE phải là mock, live hoặc replay")
        self.root = root
        self.limits = limits
        self.mode = mode
        self.max_usd = Decimal(str(max_usd))
        if not self.max_usd.is_finite() or self.max_usd < 0:
            raise LLMError("LLM_MAX_USD không hợp lệ")
        self.prices = prices or {}
        self.ledger = root / "results/llm_usage.jsonl"
        self.cache = root / ".cache/llm"

    def _check_budget(self, prompt, output, cost, call_count=1):
        rows = read_jsonl(self.ledger) if self.ledger.exists() else []
        if len(rows) + call_count > self.limits["max_calls"]:
            raise BudgetExceeded("Vượt số lượt gọi LLM")
        spent_tokens = sum(row["prompt_tokens"] + row["completion_tokens"] for row in rows)
        if spent_tokens + prompt + output > self.limits["max_total_tokens"]:
            raise BudgetExceeded("Vượt ngân sách token")
        spent = sum(Decimal(str(row["cost_usd"])) for row in rows)
        if self.mode == "live" and spent + cost > self.max_usd:
            raise BudgetExceeded("Vượt trần chi phí LLM")

    def _live(self, model, messages, params):
        key = os.getenv("LLM_API_KEY") or os.getenv("OPENROUTER_API_KEY")
        if not key:
            raise LLMError("Chế độ live cần API key")
        base = os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
        url = urllib.parse.urlsplit(base)
        if url.scheme != "https" and not (url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}):
            raise LLMError("API live yêu cầu HTTPS hoặc gateway loopback")
        request = urllib.request.Request(base + "/chat/completions",
            data=canonical({"model": model, "messages": messages, **params}).encode(),
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, method="POST")
        for attempt in range(self.limits["max_retries"] + 1):
            try:
                with urllib.request.urlopen(request, timeout=self.limits["http_timeout_s"]) as response:
                    return json.load(response), url.hostname
            except urllib.error.HTTPError as exc:
                if exc.code not in {429, 500, 502, 503, 504} or attempt == self.limits["max_retries"]:
                    raise ProviderError(exc.code) from None
            except (urllib.error.URLError, TimeoutError):
                if attempt == self.limits["max_retries"]:
                    raise LLMError("Không kết nối được nhà cung cấp LLM") from None
            time.sleep(min(2**attempt, 8))
        raise LLMError("Hết lượt thử LLM")

    def complete(self, model, messages, params, run_id, mock=None):
        key = cache_key(model, messages, params)
        path = self.cache / (key + ".json")
        self._check_budget(0, 0, Decimal(0))
        cache_hit = path.is_file() and self.mode != "mock"
        prompt_tokens = completion_tokens = 0
        cost = Decimal(0)
        if cache_hit:
            entry = read_json(path)
            if entry["model"] != model or entry["cache_key"] != key:
                raise LLMError("Cache không khớp yêu cầu")
            if self.mode == "live" and entry["mode"] != "live":
                cache_hit = False
        if cache_hit:
            response, provider = entry["response"], entry["provider"]
        elif self.mode == "replay":
            raise LLMError(f"Thiếu cache replay: {key}")
        else:
            prompt_text = "\n".join(message["content"] for message in messages)
            prompt_tokens = len(prompt_text) // 4
            if self.mode == "mock":
                response = mock()
                completion_tokens = len(response) // 4
                provider = "mock"
            else:
                if model not in self.prices:
                    raise LLMError("Chưa có giá cho model live")
                input_price, output_price = (Decimal(str(value)) for value in self.prices[model])
                estimated = len(prompt_text.encode("utf-8"))
                self._check_budget(estimated, params["max_tokens"],
                                   estimated * input_price + params["max_tokens"] * output_price)
                payload, provider = self._live(model, messages, params)
                try:
                    response = payload["choices"][0]["message"]["content"]
                    usage = payload["usage"]
                    prompt_tokens = usage["prompt_tokens"]
                    completion_tokens = usage["completion_tokens"]
                    cost = Decimal(str(usage.get("cost", prompt_tokens * input_price + completion_tokens * output_price)))
                except (KeyError, IndexError, TypeError, ValueError) as exc:
                    raise LLMError("Phản hồi LLM thiếu nội dung hoặc usage") from exc
                if not isinstance(response, str) or not cost.is_finite() or cost < 0:
                    raise LLMError("Phản hồi LLM không hợp lệ")
            entry = {"model": model, "mode": self.mode, "provider": provider,
                     "cache_key": key, "response": response}
            write_json(path, entry)
        row = {"call_id": uuid.uuid4().hex, "mode": self.mode, "model": model, "prompt_tokens": prompt_tokens,
               "completion_tokens": completion_tokens, "cost_usd": str(cost.quantize(Decimal("0.000000001"), rounding=ROUND_HALF_EVEN)),
               "cache_hit": cache_hit, "ts": utc_now(), "provider": provider, "run_id": run_id, "cache_key": key}
        if self.mode == "mock":
            self._check_budget(prompt_tokens, completion_tokens, cost)
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger.open("a", encoding="utf-8") as stream:
            stream.write(canonical(row) + "\n")
        if self.mode == "live":
            self._check_budget(0, 0, Decimal(0), call_count=0)
        return response, row
