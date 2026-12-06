# Project status

## Current phase

Phase 1 — Volve daily ingestion complete.

## Last task done

- Date — 2026-12-06
- Agent — OpenAI Codex
- Summary — Inspected the Volve workbook and ingested 15,634 unique well-days into
  `volve_daily_production` in the local DuckDB database. Preserved daily well types and
  zero-hour records, nullified invalid measurements, and documented source attribution and
  the ingestion command. Ruff, mypy and pytest passed on Windows (3 tests).

Previous task — 2026-12-06, Claude Code and OpenAI Codex: scaffolded and reviewed the project
tooling. Phase 0 was merged into `main`.

## Open issues

- The source reports positive volumes on 34 zero-hour well-days. Define how to handle those
  records before calculating operating-day rates for decline analysis.
- CI runs on both push and pull request and has no pip cache.
- `pyproject.toml` lacks author and licence metadata.

## Next step

Review the ingestion change, then use the producer well records to prepare the Arps
decline-curve inputs and backtest splits.
