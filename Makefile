.PHONY: help setup test

help:
	@echo "Targets:"
	@echo "  setup         Create venv and install deps"
	@echo "  test          Run unit tests"

setup:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

test:
	pytest -q
