# CLAUDE.md

This repository is shared between Claude Code and OpenAI Codex.
The single source of truth for project rules, architecture and phases is AGENTS.md:

@AGENTS.md

## Working agreement between agents

- Work on one phase at a time, on its own git branch (e.g. `phase-1-decline-curves`).
- Before starting, run `git pull` and read the latest commits: the other agent may have changed code.
- Never rewrite or delete another agent's work without explaining why in the commit message.
- Default split (the owner may change it):
  - **Claude Code** → architecture, domain logic (decline curves, hub model, economics), code review, docs.
  - **Codex** → scaffolding, boilerplate, tests, CI fixes, refactors.
- After finishing a task, summarise in 3-5 lines what changed and what the owner should understand.
