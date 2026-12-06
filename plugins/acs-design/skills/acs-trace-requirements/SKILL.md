---
name: acs-trace-requirements
description: Use when requirement wiring is uncertain, an implementation is partial, or design-to-code drift needs checking before a PR.
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:25+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Trace Requirements

Last updated: 2026-10-23

## Context contract

```yaml
context:
  requires: [change.requirements, design.module_contracts]
  retrieves: [design.wiring_map, design.contracts, verification.test_strategy, system.current_state, system.interface_rules, verification.latest_evidence, source.review_scope]
  produces: [verification.trace_matrix]
  updates: [system.current_state, system.interface_rules, change.verification]
  invalidates: [design.gaps, verification.unsupported_readiness, verification.affected_evidence]
  handoff_to: [implementation, testing, code_review, sync_context]
```

Shared semantics: [memory and handoff protocol](../../resources/protocols/skill-declarations.md); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Save domain records, including proposed review inputs, in Persistent Memory before formal review or dependent handoff. Run recovery belongs to Working Memory. For human-facing reports and review feedback, use [Presenter](../../resources/protocols/presenter.md); views carry source revisions and never own domain facts.

Follow [the card contract](../../resources/skills-src/design/technical/references/card-contract.md): read every accepted section, write only `## Traceability (TRC)` and `FND-TRC-*` rows. Views follow [the technical view template](../../resources/skills-src/design/technical/references/technical-view.md) and [the visual report contract](../acs-design-architecture/references/visual-report.md); run the contract's validator and fix every error before handover.

**Owns:** whether what was designed is connected, and whether what was built matches the design. **Does not own:** judging the design (other cards), code quality (`acs-review-code-quality`), running tests (`acs-analyze-test-gaps`).

## Modes

- **pre-build** — trace the design alone. Every criterion must reach an ARC/MOD owner, a wiring point, its CON items, and a TST row. Finds design holes before code exists.
- **post-build** — trace the code against the design. Scope with the coordinator-resolved range (`git diff --name-only <base>...HEAD`, a subtree, or the whole repo).

## Trace

Apply the [review evidence gate](../../resources/protocols/engineering-memory.md#review-evidence-gate) to trace evidence and `FND-TRC` findings. **If you cannot quote the motivating line, the finding is unverified**: cite the inspected `file:line` and verbatim source text; otherwise use LOW, record `unverified; confidence ≤ 5/10` in the finding, and retain it outside summaries. Never invent a quote or line number. **Code that handles a deliverable is not the deliverable**: for an artifact requirement, inspect the artifact itself; when it cannot be reached, report `UNVERIFIABLE`, not `DONE`, and record the exact next check. A handler or its tests can establish wiring evidence only.

For each criterion, one `TRC-n` row following the chain `requirement → entry (route/menu/command/job/export) → registration → MOD interface → owning module → adapter → CON items → TST test`:

```markdown
| ID | Requirement | Entry | Module | Contracts | Test | Status | Evidence | Conf |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TRC-3 | AC-2.1 | POST /orders (routes.ts:12) | MOD-2 Orders | CON-1 | TST-4 (orders.int.test.ts:30) | PARTIAL | refund branch missing, orders.ts:88 | HIGH |
```

| Status | Meaning |
| --- | --- |
| `REACHABLE` | Every link found and matches intent. A static finding, not proof by execution |
| `PARTIAL` | Found but incomplete: missing branch, stub, TODO, unhandled error path, or no test |
| `MISSING` | No code (post-build) or no design owner (pre-build) |
| `DIVERGENT` | Exists but differs meaningfully from the design: other approach, data model, or API shape |
| `UNEXPECTED` | Code in scope that no requirement or target item explains |
| `UNASSESSED` | Could not trace the wiring; name the reason (dynamic registration, external consumer, missing source access) |
| `UNVERIFIABLE` | Required artifact itself cannot be reached for inspection; cite the access limitation and exact next check, even if its handler is reachable |

For artifact criteria, `UNVERIFIABLE` takes precedence over handler-only `REACHABLE` evidence. Confirmed absence or incompleteness remains `MISSING` or `PARTIAL`. `REACHABLE` never means `DONE` or executed acceptance; preserve the [engineering evidence identity](../../resources/protocols/engineering-memory.md#testing-and-review) and distinguish static checks from execution.

Also verify dependency direction against MOD, middleware order, and error and permission paths where the chain crosses them. Do not call code unused only because static search misses it; dynamic and external consumers stay `UNASSESSED`.

**Unexpected code.** For each changed file tied to no row, decide: legitimate infrastructure or pattern extension (note it) or scope creep (`FND-TRC` row, one sentence why).

**Build order.** From MOD dependencies, list non-`REACHABLE` rows in topological order, the ones that unblock the most first. Cycles are a MOD finding.

## Scoped repairs

Only in post-build mode, only within the requested scope, and only when the evidence is conclusive: fix broken registrations, stale links, missing exports, and obsolete local guidance. Preserve unique rationale and user-authored rules. Record each repair in the section. A `DIVERGENT` row is never "repaired" here: the design owner decides whether the code or the design changes.

## Output

The `TRC` section holds the summary counts, the matrix, unexpected code, build order, repairs, and the commands and environment used. Its `### Open` names which non-`REACHABLE` rows `acs-review-code-quality` should focus on. Keep unverified `FND-TRC` entries in an appendix within this card's section, outside summaries and blocking findings; the matrix still retains `UNVERIFIABLE` criteria with their limitations and next checks.

## Done when

Every in-scope criterion has a status with evidence and every gap has one next action. Route `MISSING` and `PARTIAL` to `acs-implement`, `DIVERGENT` to the owning card, test gaps to `acs-analyze-test-gaps`, and broad doc drift to `acs-sync-context`.

## When NOT to use

- For production-readiness code review, use [acs-review-code-quality](../../resources/skills-src/test/review/acs-review-code-quality/SKILL.md) (reference procedure; capability not installed).
