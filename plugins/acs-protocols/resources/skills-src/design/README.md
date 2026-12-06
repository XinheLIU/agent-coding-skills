---
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:23+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Design

Last updated: 2026-12-05

How the product should work, at three levels: what capabilities it provides (requirements), how users experience it (UX), and how the system is structured under the hood (technical). Three sequential sub-phases with explicit boundaries and handoffs — run the full [`design` workflow](../../../workflows/design.md) or enter individual sub-phases directly.

| Sub-phase | Defines | Directory |
| --- | --- | --- |
| Requirements | WHAT capabilities the product provides | `requirements/` |
| UX | HOW those capabilities are delivered (interaction + visual) | `ux/` |
| Technical | HOW to engineer them (architecture, modules, contracts, test strategy, traceability) | `technical/` |

Requirements feed UX and technical design both. UX and technical design feed `build/acs-plan-delivery` with accepted artifacts, revisions, and unresolved blockers; `acs-implement` consumes the resulting ready slices. UX also feeds production code via `ux/acs-design-implement`. Existing accepted designs can satisfy a slice without rerunning every sub-phase.

## When to enter — and when to skip

Entered from [`plan`](../../../workflows/plan.md) when `product.html` has accepted intent. The three sub-phases run sequentially; each produces a durable artifact the next consumes.

### Requirements (`requirements/`)

Enter when accepted product intent exists but functional requirements and testable acceptance criteria have not been written.

- `requirements/settle-requirements` — define what capabilities the product provides: observable behavior per actor and condition, acceptance criteria in Given/When/Then form, explicit scope boundary. Output: `specs/<spec>.md`.

Skip requirements when an existing canonical spec already covers the change. Route scope changes back to `plan`, not here.

### UX (`ux/`)

Enter when what the user sees or navigates is undecided. Prerequisite: `specs/<spec>.md` from requirements. Shared design understanding is a triad — `product.html` is why, root `DESIGN.md` is how, `docs/design/prototype.html` is what. The pipeline runs in stages — enter at the earliest unsettled one:

- `ux/design-context` — no design authority yet (no root `DESIGN.md`; a legacy `docs/design/system.md` counts but should be migrated), or a reference site/brand to import
- `ux/validate-prototype` — validate whether a design approach is worth building; throwaway variants, decision recorded, control returns
- `ux/design-interaction-flow` — flows, layout, information hierarchy, or five-state coverage undecided; locks wireframe sections in the canonical prototype
- `ux/visual-design-variants` — structure locked, visual direction open; merges the winner as the styled section
- `ux/acs-design-implement` — styled section approved, needs production code
- Full pipeline doc: [`workflows/design.md`](../../../workflows/design.md); UX system + external dispatch: [`ux/README.md`](ux/README.md); external tool catalog: [`ux/external-skills.md`](ux/external-skills.md)

UX skills operate on the whole product, not individual pages. One design document (`docs/design/prototype.html`) encodes the complete product vision; sections transition from wireframe → styled → implemented as gates are passed.

### Technical (`technical/`)

Enter when the system's shape is undecided. Prerequisite: `specs/<spec>.md`; `docs/design/prototype.html` strongly recommended.

Technical design is five aspect cards writing one record, `docs/design/technical-design.md`, with one derived view (see [`technical/README.md`](technical/README.md)):

- `technical/technical-design` — router: scope challenge, picks cards, consolidates the findings ledger and verdict
- `technical/design-architecture` (ARC) — system shape, shared foundations, fit, decisions; design or brownfield/architecture review
- `technical/design-modules` (MOD) — responsibilities, interfaces, dependency rules, wiring, migration
- `technical/design-contracts` (CON) — invariants, pre/postconditions, error semantics, failure modes
- `technical/design-test-strategy` (TST) — critical paths, test layers, seams, gates
- `technical/trace-requirements` (TRC) — requirement-to-code reachability before and after build

Use `plan/acs-explore-unknowns` for multi-session decision wayfinding. Technical design handles NFR analysis, domain clarification, boundary refactoring, splitting, and design challenge inside the owning workflow node rather than exposing separate technical skills.

Skip to `build/` when `DESIGN.md` exists with settled module boundaries and interface contracts, vocabulary is stable, and the change fits the existing architecture.

Both UX and technical branches may run for the same effort. Every design skill can read the product document resolved through `docs/agents/memory.md` and the configured run recovery entry. Each skill also runs standalone.

---

## Layer Context

The `design/` phase operates in the **Business Layer (业务层)**: defining *how* capabilities are delivered, both in terms of user experience (UX design) and system structure (technical design). Design skills answer questions about flows, interactions, module boundaries, contracts, and business rules.

See [layer-model](../../../protocols/layer-model.md) for the full three-layer model and how product, business, and engineering concerns interact.
