# Agent Instructions

Last updated: 2026-11-11

## Memory and context

[`docs/agents/memory.md`](docs/agents/memory.md) is the routing index: work root, retention window, decision-record home, and the census exclusion rules. Read it before writing anything durable, or before auditing which documents belong where.

Decisions are recorded in [`docs/adr/`](docs/adr) and summarized in [`CHANGELOG.md`](CHANGELOG.md) under the release that shipped them. Execution plans and checklists belong in the gitignored work root, not in tracked directories.

**Path-scoped context**: See `.claude/rules/` for additional context that loads when editing specific areas (protocols, references, authoring skills).

## Skill description budget

**Why**: The 260-byte limit per skill description and 5,000-byte total ensure all 45+ skill descriptions fit in a single context window during skill selection. This threshold was measured from Claude 3.5 Sonnet prefix budget testing on 2026-09-20.

**Enforcement**: `python3 system/evals/validate_suite.py` checks these limits.

**Expiry**: Revisit when frontier models change tokenization or skill count exceeds 60.

## Repository boundary

- `system/` is the product being designed and maintained in this repository.
- `references/` is an optional local corpus of copied upstream skills. It is intentionally gitignored and may not exist in every clone.

## Local reference workspace

When comparing, evaluating, or adapting external skills, explicitly inspect `references/` through the filesystem. Do not rely on `git status`, `git ls-files`, or repository history to reveal it. Read `references/README.md` first when present.

Treat `references/` as read-only source material:

- Never stage, force-add, commit, or distribute anything under `references/`.
- Keep the root-anchored `/references/` rule in `.gitignore`.
- Do not edit a copied skill to implement the system.
- Extract the useful principle, then implement and document the adapted design under `system/`.
- Preserve provenance when a reference influences a system decision.

## Shared frontend

The public catalog frontend is owned by the sibling `../../skills/agent-skills` repository. This repository publishes only `catalog/skill-set.json`; do not recreate or maintain a separate frontend here.

When the user asks to launch, run, open, preview, or test the frontend locally from this repository:

1. Run `node scripts/build-catalog.mjs --local` in `../../skills/agent-skills`.
2. Start `python3 -m http.server 4174 -d docs` in `../../skills/agent-skills`. If port `4174` is occupied, choose the next available port without terminating an unknown process.
3. Verify the local catalog loads, then give the user the exact `http://127.0.0.1:<port>/` URL and keep the server running.
