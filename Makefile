PYTHON ?= python
CP ?= 0
export LLM_MODE ?= mock

.PHONY: setup preflight check test all submit-check clean baseline analyze propose lock val gate release drill freeze report up down status

setup:
	@if command -v uv >/dev/null 2>&1; then uv sync --locked; else $(PYTHON) -m venv .venv && .venv/bin/python -m pip install --require-hashes -r requirements.lock; fi

preflight test all submit-check clean analyze propose lock gate freeze up down status:
	$(PYTHON) run.py $@

check:
	$(PYTHON) run.py check CP$(CP)

baseline:
	$(PYTHON) run.py dev --version v0

val:
	$(PYTHON) run.py val --version v1

release:
	$(PYTHON) run.py release --approve

drill:
	$(PYTHON) run.py rollback-drill

report:
	$(PYTHON) run.py report-tables
