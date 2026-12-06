# AGENTS.md — EG Gas Hub Planner

Instructions for AI coding agents (Codex, Claude Code, etc.) working in this repository.

## Project goal

Build an end-to-end, portfolio-grade tool that answers one business question:

> **How much feed gas will reach the Punta Europa complex (EG LNG, Bioko Island, Equatorial Guinea)
> each year, when does a supply gap appear, and what is it worth economically to close it?**

Target audience: planning, asset-management and commercial teams of upstream operators, LNG
plant owners and national energy companies in the Gulf of Guinea. The code must look like something a
junior data engineer on such a team would ship: clean, tested, documented, reproducible.

## Owner context

- Owner: Data Science / Big Data / AI engineering student (ENSA Tétouan).
- OS: **Windows 11**. All commands in docs must work in PowerShell. Prefer `pathlib` over hard-coded
  path separators. Docker Desktop is the container runtime.
- Explain non-obvious engineering or petroleum concepts briefly in code comments or docstrings:
  the owner is learning the domain while building.

## Data rules (non-negotiable)

1. **Only public or synthetic data.** Never invent data and present it as real.
2. **Volve (Equinor)** is the real-data benchmark for production forecasting. Respect its licence
   and cite it in the README.
3. **Equatorial Guinea fields** (Alba, Alen, Aseng, Yoyo-Yolanda, EG-27, others) have no public
   field-level production series. Model them as **scenarios** driven by parameters in
   `config/fields.yaml`. Every parameter must have a `source` (URL or document) or be marked
   `assumption: true` with a one-line rationale.
4. Raw data goes to `data/raw/` (git-ignored), processed data to `data/processed/` (git-ignored).
   Provide download/ingest scripts instead of committing data.

## Architecture

```
eg-gas-hub-planner/
├── config/
│   ├── fields.yaml          # per-field scenario parameters + sources
│   └── prices.yaml          # price scenarios (low / base / high)
├── data/{raw,processed}/    # git-ignored
├── notebooks/               # exploration only; logic must live in src/
├── src/eghub/
│   ├── ingest/              # Volve + public price data loaders
│   ├── decline/             # Arps decline curves + ML forecasting
│   ├── hub/                 # feed-gas aggregation, capacity gap
│   ├── economics/           # revenue, NPV, breakeven, Monte Carlo
│   └── api/                 # FastAPI app
├── app/                     # Streamlit dashboard
├── tests/                   # pytest
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── .github/workflows/ci.yml
```

## Tech stack

- Python 3.11+, pandas, numpy, scipy (curve fitting), scikit-learn, LightGBM
- DuckDB as the local analytical store
- MLflow for experiment tracking (decline models)
- FastAPI + Pydantic for the API; Streamlit + Plotly for the dashboard
- pytest, ruff (lint + format), mypy (gradual), pre-commit
- Docker + GitHub Actions CI (lint, type-check, tests)

## Phases (work in this order; one phase per branch / PR)

### Phase 0 — Scaffold
Repo structure, `pyproject.toml`, ruff/pytest/pre-commit, CI workflow, empty package, README skeleton.
Done when: `pytest` and `ruff check` pass in CI.

### Phase 1 — Decline curves on Volve (real data)
- Ingest Volve daily production per well into DuckDB.
- Implement Arps decline (exponential, hyperbolic, harmonic) with `scipy.optimize.curve_fit`.
- Implement an ML forecaster (LightGBM on lag/rolling features) for comparison.
- Backtest: train on the first N months, forecast the rest; report MAE / MAPE per well.
- Log runs to MLflow.
Done when: a notebook + report shows Arps vs ML performance with honest error metrics.

### Phase 2 — Punta Europa feed-gas model
- `config/fields.yaml`: per field → start year, plateau rate (mmcfd), plateau duration,
  decline type and parameters, uncertainty ranges, source.
- Aggregate annual feed gas supply per field (stacked profile).
- Compare against plant processing/liquefaction capacity (parameter with source) → **supply gap
  by year** and **capacity utilisation**.
- Scenario switches: "confirmed projects only" vs "confirmed + Yoyo-Yolanda" vs "+ EG-27".
Done when: one function returns a tidy DataFrame `year, field, supply_mmcfd, scenario` and gap metrics.

### Phase 3 — Economics
- Convert gas volumes to LNG output and revenue under price scenarios (`config/prices.yaml`).
- NPV and breakeven price for adding a new supply source (e.g. a tieback).
- Monte Carlo over reserves, decline and price uncertainty → P10 / P50 / P90.
- Keep the fiscal model simple and documented; label it "simplified, illustrative".
Done when: economics are unit-tested and P10/P50/P90 outputs are reproducible with a fixed seed.

### Phase 4 — Product
- FastAPI endpoints: `/scenarios`, `/supply`, `/gap`, `/economics`.
- Streamlit dashboard: stacked supply chart, gap chart, scenario selector, price sliders, P10/P50/P90.
- Dockerfile + docker-compose (api + dashboard). Deploy dashboard (Streamlit Community Cloud or similar).
Done when: `docker compose up` runs everything locally and a public demo link exists.

### Phase 5 — Strategic decision + write-up
- Analysis: hub-based second LNG train vs standalone FLNG — qualitative + simple quantitative comparison.
- Final README: business problem, architecture diagram, key results, assumptions, limitations.
- Short executive summary (1 page) suitable for recruiters and IFP School application.

## Coding conventions

- Type hints on all public functions; docstrings in Google style.
- Pure functions in `src/`; side effects (I/O, plotting) at the edges.
- Every module in `decline/`, `hub/`, `economics/` has tests. Test physics/finance sanity:
  rates never negative, cumulative production monotonic, NPV decreases as discount rate rises.
- No secrets in code. Config via YAML + environment variables.
- Small, focused commits with clear messages (Conventional Commits style).

## Shared status

After every task, update docs/STATUS.md.

## What NOT to do

- Do not fabricate production numbers, capacities or prices without a source or an `assumption` flag.
- Do not put business logic in notebooks or in the Streamlit app.
- Do not add heavy infrastructure (Spark, Kubernetes) unless a phase explicitly requires it.
