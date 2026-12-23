.DEFAULT_GOAL := help
.PHONY: help doctor setup check backup syntax dev web build
PYTHON ?= .venv/bin/python

help:
	@echo 'Targets: help doctor setup check backup syntax dev web build'
	@echo 'Run make setup once, then make check (syntax build).'
	@echo 'backup saves committed Git history only, outside this checkout.'

doctor:
	@for tool in git python3 node npm; do command -v "$$tool" || exit 1; done

setup: doctor
	python3 -m venv .venv
	.venv/bin/python -m pip install -r requirements.txt
	npm --prefix zaxis-web ci

check: syntax build
	git diff --cached --check

backup:
	@set -eu; umask 077; dir=$$(mktemp -d "$$HOME/$$(basename "$$PWD")-backup.XXXXXXXX"); \
	git bundle create "$$dir/history.bundle" HEAD --branches --tags; \
	git bundle verify "$$dir/history.bundle" >/dev/null; \
	echo "Committed history saved to $$dir/history.bundle"

syntax:
	"$(PYTHON)" -m compileall -q api services main.py

dev:
	"$(PYTHON)" -m uvicorn main:app --reload

web:
	npm --prefix zaxis-web run dev

build:
	npm --prefix zaxis-web run build
