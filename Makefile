.PHONY: smoke install test

install:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -e ".[dev]"

smoke:
	./scripts/smoke.sh

test:
	. .venv/bin/activate && python3 -m pytest tests/ -q
