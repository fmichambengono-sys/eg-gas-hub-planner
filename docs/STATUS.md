# Project status

## Current phase

Phase 0 — Scaffold (reviewed, ready to merge once CI is green).

## Last task done

- Date — 2026-12-06
- Agent — Claude Code
- Summary — Reviewed Codex's Phase 0 scaffold against AGENTS.md and fixed the important gaps on
  `phase-0-scaffold`:
  - CI now runs `ruff check`, `ruff format --check`, `mypy` and `pytest` (AGENTS.md asks for
    lint + type-check + tests; format and type-check were missing).
  - `pyproject.toml`: explicit ruff rule set (E, W, F, I, B, UP; line length 100) and a gradual
    `[tool.mypy]` config so both agents are held to the same rules.
  - `.pre-commit-config.yaml`: added `pre-commit-hooks` (large-file guard at 500 KB, YAML/TOML
    checks, merge-conflict markers, whitespace/EOF) and `ruff --fix`.
  - `.gitignore`: covers DuckDB files, Parquet, MLflow artifacts/SQLite backend, `.env.*`,
    build outputs, coverage and notebook checkpoints, so data cannot be committed by accident.
  - Verified locally: ruff, ruff format, mypy, pytest and `pre-commit run --all-files` all pass.

Previous task — 2026-12-06, OpenAI Codex: created the source layout, editable package, tooling,
smoke test and GitHub Actions workflow.

## Open issues (minor, not blocking Phase 0)

- No runtime dependencies declared yet in `pyproject.toml`; add them with Phase 1 (pandas, numpy,
  scipy, duckdb, ...).
- CI runs twice on PR branches (`push` + `pull_request` without branch filter) and has no pip cache.
- Smoke test only imports `eghub`; real tests arrive with Phase 1.
- `.gitattributes` forces LF everywhere; revisit if `.bat`/`.cmd` scripts are added.
- `pyproject.toml` lacks authors/licence metadata.

## Next step

Owner: check CI on `phase-0-scaffold`, open/merge the PR into `main`. Then start Phase 1
(Volve production ingestion into DuckDB) on a new branch `phase-1-decline-curves`.
