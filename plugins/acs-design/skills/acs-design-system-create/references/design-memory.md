---
protocol: acs:design-memory
version: 1.4.0
status: stable
canonical: https://github.com/XinheLIU/agent-coding-skills/blob/main/system/protocols/design-memory.md
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:25+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Design Memory Contract

Last updated: 2026-12-05

Design skills contribute to one shared design understanding. A skill owns its reasoning method, not the understanding itself. Read this contract before reading or updating design memory. It also applies when a skill runs standalone.

## Lifecycle and authority

The [shared protocol](../../../resources/protocols/skill-declarations.md) defines Working and Persistent Memory, relationships, freshness and handoffs. Applicable DESIGN.md rules belong to Persistent Current; technical contracts, proposed designs, prototype sections and consequential decisions belong to Persistent Changes. Product records may also contain Intent. All link the same canonical change and requirement/criterion IDs. Prototypes preserve design intent; code establishes actual behavior.

Before formal review or downstream reliance, save the proposal and exact visual artifacts as `proposed` Persistent records. Follow [Presenter](../../../resources/protocols/presenter.md#review-reconciliation) when receiving feedback: bind acceptance to the reviewed subject, version and scope, retain retrievable content/assets, and deduplicate actual feedback. A prototype's layout and interactions are domain meaning, not a disposable report. Presenter may display them but cannot regenerate an accepted version as a substitute for retaining it.

At acceptance, retain consequential rationale beside the design or in the change's decision home (new local default `docs/changes/<change-id>/decisions/<decision-id>.md`). Record ID, status, scope, decision, basis/alternatives, consumed requirement/token/contract revisions, `depends_on`, `affects`, and `supersedes` when applicable. Keep previous decisions; mark applicability `needs review` when relevant premises change. Do this before implementation; component documentation is not a prerequisite. Minor visual choices need no new ADR, but consequential rationale must not live only in scratch.

## The triad

Shared design understanding is three durable documents, answering three different questions:

| Question | Document | What it holds | Owned by |
| --- | --- | --- | --- |
| **Why** | `<product-docs>/<product-slug>/product.html` | Product intent: personas, problems, capabilities, journeys, scope. See [product-memory.md](../../../resources/protocols/product-memory.md). | Product skills. When no product docs exist, `acs-map-current-product` infers the baseline from the repo. |
| **How** | `DESIGN.md` at the project root | Design authority: visual tokens in YAML frontmatter (colors, typography, spacing, radius, motion), plus prose — aesthetic rationale, component foundations, accessibility rules, provenance. | `acs-design-context` (native), or an accepted external ⑤ acs-design-context capability. |
| **What** | `docs/design/prototype.html` | The canonical prototype: rendered structure and visuals per surface, all five states switchable, fidelity and lock markers, links back to the why. | The pipeline stage whose gate the change passed through. |

A reader who opens these three files knows what the product is for, what its design rules are, and what the design actually looks like — without reconstructing any effort's working files. Separately linked accepted contracts and consequential decisions are also durable. Unreferenced drafts and raw experiments remain Working; preserve rejected or proposed variants when review history or future work needs them, including the exact reviewed content and necessary assets.

**Placement across projects.** `DESIGN.md`, the canonical prototype and component records stay in the project that ships the surface. Tokens or a component library that several projects share have one source — the project that ships them, or the workspace when none does. Each consuming `DESIGN.md` cites that source with a consumed revision and holds the rules specific to its project; a visual value traces to `DESIGN.md` or to the shared source it cites. When tools need the shared tokens inline, the frontmatter may carry them as a pinned copy labelled with source and revision, refreshed rather than edited. A changed shared source marks each citing design `needs review`. See [context placement](../../../resources/protocols/context-placement.md#placement-table).

## The technical record

The triad covers experience. Structure has one canonical record beside it: `docs/design/technical-design.md` (or an established home recorded in `docs/agents/memory.md`), with the derived view `docs/design/technical-design.html` rebuilt by Presenter. Five aspect cards and a router write it under the [card contract](../../../resources/skills-src/design/technical/references/card-contract.md):

| Section | Prefix | Owner | Holds |
| --- | --- | --- | --- |
| Overview | — | `acs-technical-design` | Scope decision, card scorecard, verdict, next action |
| Architecture | `ARC-` | `acs-design-architecture` | Capability map, current/ideal/feasible target, shared foundations, fit, decision ledger |
| Modules & Interfaces | `MOD-` | `acs-design-modules` | Responsibilities, interfaces, dependency direction, wiring, migration |
| Contracts & Correctness | `CON-` | `acs-design-contracts` | Invariants, operation contracts, error semantics, failure modes |
| Test Strategy | `TST-` | `acs-design-test-strategy` | Critical paths, layer assignment, verification map, gates |
| Traceability | `TRC-` | `acs-trace-requirements` | Requirement → entry → module → contract → test status matrix |
| Findings Ledger | `FND-<prefix>-` | each card, own rows | Every design and review finding, one table |

A card edits only its own section and ledger rows. Change-scoped work references record IDs from `docs/changes/<change-id>/` instead of forking the record. Per-skill report files (audit reports, plan reviews, gap analyses) are not created; the record and its view are the whole output.

## Documents and routing

- Working Memory: `<work-root>/<effort>/design/` — wireframe drafts, variant HTMLs, the capability record (`capabilities.md`), draft decision notes, and throwaway prototypes under `prototypes/<slug>/`.
- Durable: the triad above, plus `docs/design/components/<name>.md` — the per-component implementation record (API, states, choices the code cannot show).
- Routing stays in `docs/agents/memory.md` and the single configured run recovery entry (default `<work-root>/<run-id>/state.md`), exactly as for product memory. Resolve explicit user paths first, then memory configuration and active-state pointers. The work root defaults to `.scratch/`.

MECE guides the boundary, not a hard constraint: a fact needed after the effort ends must reach the triad or linked Persistent Changes; unshared exploration stays in Working; a still-proposed review input is already Persistent. The durability test is unchanged — if the work root were deleted, would the project lose a fact it still needs?

**Legacy.** `docs/design/system.md` remains readable while it is still the canonical token source; `acs-design-context` folds it into `DESIGN.md` on its next run and leaves a one-line pointer behind. Older efforts' `interaction/state-table.md` and `visual/approved.html` remain readable as working intermediates; the canonical prototype supersedes them as the durable handoff.

## The canonical prototype

`docs/design/prototype.html` is one self-contained, git-tracked HTML document under the [Canonical HTML record format](../../../resources/protocols/canonical-html-records.md); its stable identity, self-containment, and closed-attribute discipline (including `data-attr-reason`) come from that format. Design-specific vocabulary:

- **One `<section>` per surface** (a screen, page, or self-contained component), carrying:
  - `data-surface="<kebab-slug>"` — stable identity, preserved across edits
  - `data-capability="<relative-path>#<record-id>"` — link to the `product.html` capability or journey this surface serves (the why)
  - `data-fidelity="wireframe | styled | implemented"`
  - `data-structure="open | locked"`
  - `data-updated="YYYY-MM-DD"`
- **Visible reference links per section** identify the canonical change, relevant requirement/criterion IDs, accepted decision references and consumed revisions. Use ordinary links and text rather than a parallel metadata store.
- **All five states rendered** inside each section as `data-state="loading | empty | error | success | partial"` blocks, driven by one shared state switcher (floating control, keyboard-accessible). Five-state coverage is checked by the presence of the five blocks, not by prose.
- **Every visual value is a CSS custom property** declared at `:root` with a provenance comment naming `DESIGN.md` and the consumed token revision plus the date it was last synced; the date alone does not prove freshness. At `wireframe` fidelity, sections use only the grayscale wireframe palette; token properties apply from `styled` onward.
- **Implemented sections** additionally carry `data-component="<source-path>"` and `data-component-doc="docs/design/components/<name>.md"`.

## Fidelity and locking

The pipeline's two invariants are markers in the prototype, so they are checkable rather than prose:

1. **Structure before visuals.** A section enters at `wireframe` fidelity — grayscale boxes, labels, all five states, no brand styling. Approval of structure sets `data-structure="locked"`. From then on, styled passes may vary only token-governed visual properties; any change to layout, navigation, or state transitions reopens the section (`data-structure="open"`, back to `wireframe`) and routes through `interaction-design`.
2. **One canonical how.** Every visual value in a `styled` or `implemented` section traces to `DESIGN.md`. Engine- or tool-invented values are reconciled into `DESIGN.md` tokens or rejected. If a variant choice reveals the authority itself is wrong — a missing token, an accent that cannot carry the hierarchy — that is a `DESIGN.md` change through `acs-design-context`, not a local override.

Stage transitions:

| Stage | Transition it owns |
| --- | --- |
| `interaction-design` | Creates or reopens sections at `wireframe`; sets `data-structure="locked"` at its approval gate |
| `acs-visual-design-variants` | Explores variants in the working layer; at approval merges the winner into the section, `wireframe → styled` |
| `acs-design-implement` | Ships code; marks the section `implemented` with component pointers |
| `prototype` (utility) | None — its outputs are throwaway and never merge directly; the stage that raised the question folds the decision in through its own gate |

## Supersession

Shipped code is canonical **behavior**; the prototype is canonical **intent**. When they diverge, report the divergence rather than silently editing either. Record the affected intent/behavior and route reassessment to the design owner. Reopen a section only for an accepted design change. Do not require a synchronized second implementation of the UI; an `implemented` marker and source/component-doc pointers provide traceability, not proof that the prototype reproduces every shipped behavior.

## Coordination and the capability record

At a gate, the design skill returns accepted decision/contract and surface references, consumed revisions, delta, questions, and next action. The coordinator applies run-state updates, capability discovery/dispatch, and serialized writes under [workflow coordination](../../../resources/protocols/context-coordination.md). Capability rows are Working Memory; disjoint rows do not permit concurrent file writes.

## Promotion

| Working fact | Promotes to | Via |
| --- | --- | --- |
| Accepted state definitions and flows | canonical change spec/criteria; product records link them | `acs-write-prd` reconciles product scope |
| Contested token-authority decision | an ADR | `domain-modeling` |
| Reusable component conventions | `docs/conventions` | `acs-sync-context` |
| Approved structure or visual treatment | the canonical prototype section | the owning stage's approval gate |
| Consequential variant or interaction choice | accepted design/change decision with basis, alternatives, and revisions | owning stage at acceptance |

## External ⑤ tools

When an accepted `⑤ design context` capability (per the ux dispatch contract) owns the `DESIGN.md` lifecycle, native skills read `DESIGN.md` as canonical regardless of who maintains it, route writes through the tool where the user accepted that, and reconcile its output against this contract. `DESIGN.md`'s format — YAML frontmatter tokens plus prose — is the ecosystem convention those tools already maintain; the native path writes the same shape.
