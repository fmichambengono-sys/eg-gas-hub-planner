# EG Gas Hub Planner

**Feed-gas forecasting and economics for the Punta Europa LNG complex (Equatorial Guinea).**

> 🚧 Work in progress — see the roadmap below.

## The business problem

Equatorial Guinea's Punta Europa complex (EG LNG, Alba gas plant, power and methanol) was built
around the Alba field, which is now in decline. The country's **Gas Mega Hub** strategy aims to keep
the complex full by tying in gas from other fields (Alen, Aseng, cross-border Yoyo-Yolanda, and
potential new blocks such as EG-27).

This project answers three questions:

1. **How much feed gas will reach Punta Europa each year?**
2. **When does a supply gap appear, and how large is it?**
3. **What is it worth economically to close that gap, and under which price conditions?**

## Approach

| Step | What | Data |
|------|------|------|
| 1 | Decline-curve forecasting (Arps vs LightGBM), backtested | Equinor Volve (real) |
| 2 | Field-by-field feed-gas scenarios + capacity gap | Public sources, documented assumptions |
| 3 | LNG revenue, NPV, breakeven, Monte Carlo (P10/P50/P90) | Public price data |
| 4 | API + interactive dashboard | — |
| 5 | Strategic analysis: second LNG train vs FLNG | — |

## Data & assumptions

- No public field-level production series exist for Equatorial Guinea. Field profiles are
  **scenario-based**: every parameter in `config/fields.yaml` is either linked to a public source or
  explicitly flagged as an assumption. Results are illustrative, not official forecasts.

## Data sources

Volve daily production and injection data were released by **Equinor and the former Volve licence
partners** under the [Equinor Open Data Licence](https://www.equinor.com/content/dam/statoil/documents/what-we-do/Equinor-HRS-Terms-and-conditions-for-licence-to-data-Volve.pdf).
See [Equinor's Volve data release](https://www.equinor.com/energy/volve-data-sharing) and the
[workbook redistribution by ser-arthur](https://github.com/ser-arthur/volve-field-data-analysis).

Save the redistributed `oilwell_production_data.xlsx` as `data/raw/volve_production_data.xlsx`.
From the repository root, run:

```powershell
python -m eghub.ingest.volve
```

The command reads `Daily Production Data` and refreshes only the `volve_daily_production` table
in `data/processed/eghub.duckdb`. It uses the source wellbore name and daily `WELL_TYPE`
(`OP` for oil production and `WI` for water injection). Volumes are daily totals in standard
cubic metres (Sm³). Invalid measurements become SQL `NULL`. Zero-hour days retain their recorded
volumes. Both the original workbook and the local database are Git-ignored.

## Tech stack

Python · pandas · scipy · LightGBM · DuckDB · MLflow · FastAPI · Streamlit · Docker · GitHub Actions

## Quickstart (Windows / PowerShell)

```powershell
git clone https://github.com/fmichambengono-sys/eg-gas-hub-planner.git
cd eg-gas-hub-planner
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
ruff check .
pytest
```

## Roadmap

- [x] Phase 0 — Scaffold, CI
- [ ] Phase 1 — Decline curves on Volve
- [ ] Phase 2 — Punta Europa feed-gas model
- [ ] Phase 3 — Economics & Monte Carlo
- [ ] Phase 4 — API, dashboard, Docker, deployment
- [ ] Phase 5 — Second train vs FLNG analysis, final write-up

See [the shared status log](docs/STATUS.md) for the latest handoff.

## Disclaimer

Independent educational project. Not affiliated with, endorsed by, or using confidential data from
any company or government entity. Field and company names are mentioned only as they appear in
public sources. Results are illustrative scenarios, not official forecasts or investment advice.

## Author

Fermin Daniel Micha — Data Science, Big Data & AI engineering student (ENSA Tétouan).
Focus: data & AI for the energy sector in the Gulf of Guinea.
