"""Lab-specific model defaults, pricing, and budget configuration."""
import os

from .contracts import ROOT, read_json
from .llm_client import Client, ProviderError

SEED = 2311
DEFAULT_MODEL = "qwen/qwen3-coder-30b-a3b-instruct"
BACKUP_MODEL = "google/gemma-3-27b-it"
# Prices in USD per token. Recheck the provider catalog before using live mode.
PRICES = {DEFAULT_MODEL: ("0.00000007", "0.00000028"),
          BACKUP_MODEL: ("0.00000008", "0.00000016"),
          "qwen/qwen3-coder-next": ("0.00000012", "0.0000008")}


def env_file(path):
    if not path.is_file():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.split(" #", 1)[0].strip().strip("'\"")
    return values


class LabLLM:
    def __init__(self, root=ROOT):
        self.limits = read_json(root / "budget.json")
        config = {**env_file(root / ".env.example"), **env_file(root / ".env"), **os.environ}
        mode = config.get("LLM_MODE", "mock")
        if mode == "live":
            for key in ("LLM_API_KEY", "OPENROUTER_API_KEY", "LLM_BASE_URL"):
                if config.get(key) and key not in os.environ:
                    os.environ[key] = config[key]
        self.model = config.get("LLM_MODEL") or DEFAULT_MODEL
        self.backup = config.get("LLM_MODEL_BACKUP") or BACKUP_MODEL
        self.client = Client(root, self.limits, mode, config.get("LLM_MAX_USD", "0.45"), PRICES)
        self.params = {"temperature": 0, "seed": SEED, "max_tokens": self.limits["max_output_tokens_per_call"]}

    @property
    def mode(self):
        return self.client.mode

    def call(self, messages, run_id, mock, cache_context=None):
        params = self.params
        if cache_context is not None:
            # Configuration hash participates in cache identity even when its state is not prompted.
            params = {**params, "user": cache_context}
        try:
            return self.client.complete(self.model, messages, params, run_id, mock)
        except ProviderError as exc:
            if exc.status not in {404, 410, 429, 500, 502, 503, 504} or self.backup == self.model:
                raise
            return self.client.complete(self.backup, messages, params, run_id, mock)
