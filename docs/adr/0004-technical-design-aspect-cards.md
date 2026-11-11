# Cut technical design into aspect cards that share one record

Last updated: 2026-11-11

Change: technical design reorganization
Status: accepted
Basis: review of the design/technical and test/review skill sets, 2026-09-29
affects: `system/skills-src/design/technical/**`, `system/skills-src/test/review/**`, `system/protocols/design-memory.md`, `system/protocols/skill-declarations.md`, `catalog/skill-set.json`

Technical design had been split by activity instead of by aspect. Four thin design skills (architecture, foundation, modules, validate-codebase) sat beside four thick review skills (review-architecture, audit-architecture, review-design-doc, review-implementation-gaps). Design and review of the same aspect lived in different skills and different phases. Each skill wrote its own file (`technical-design.md`, `AUDIT.md`, `eng-reviews/review-architecture-*`, `plan-review-*`, `gap-analysis-*`), and three per-skill HTML report contracts did not agree. Two skills traced design to code with near-identical status vocabularies. No skill designed a test strategy, contracts got a single sentence, and `system.invariants` had consumers but no producer.

The set is now five vertical aspect cards plus a thin router:

- `acs-design-architecture` (ARC)
- `acs-design-modules` (MOD)
- `acs-design-contracts` (CON)
- `acs-design-test-strategy` (TST)
- `acs-trace-requirements` (TRC)
- `acs-technical-design`, the router

Each card assesses the current state, designs the target, and reviews a proposal for its one aspect. Each writes its own section of `docs/design/technical-design.md` and its own rows in one findings ledger. One HTML view is derived from that record.

## Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|---|---|---|---|
| Keep design/review split, share output format | Fixes scattered files | Each aspect's judgment in two places, can drift | Doesn't solve fundamental fragmentation |
| One large technical-design skill | Single output, unified view | Recreates imbalance, can't run one aspect alone | Loses modularity, too coarse-grained |
| Four cards (fold test strategy into contracts) | Fewer skills to maintain | Verification planning becomes orphaned subsection | Test strategy gap was core finding from review |
| Keep separate foundation skill | Preserves existing boundary | Foundations duplicate ARC decisions and MOD contracts | No unique responsibility remained |

## Consequences

- Deleted with no compatibility stubs, following the phase reorganization in ADR-0001:
  - `acs-audit-architecture`, `acs-design-foundation` and `acs-validate-codebase`
  - `acs-review-architecture`, `acs-review-design-doc` and `acs-review-implementation-gaps`
- Their lenses moved to exactly one card each.
- `system/agents/` is deleted. Its 26 prompt files repeated lenses that belong to skills:
  - the 12 architecture explorer/reviewer prompts became ARC's deep-mode checklist, `acs-design-architecture/references/architecture-lenses.md`
  - the 13 domain and `code-reviewer` prompts became `acs-review-code-quality/references/domain-lenses.md`
  - `tdd-builder` repeated the `acs-implement` / `acs-tdd` delivery flow

  A lens runs inline, or as a delegated task whose instruction is its section of the reference, so delegation needs no separate agent file.
- `acs-review-code-quality`, `acs-refactor-code` and `acs-analyze-test-gaps` stay change- or code-level tools. They consume the record:
  - code quality reads `FND-ARC` and `TRC` rows
  - refactoring preserves `CON` invariants
  - test gaps start from `TST` critical paths
- `verification.trace_matrix` replaces `implementation_gap_map` and `implementation_alignment`.
- The design memory contract (v1.3.0) names the technical record next to the UX triad.

## Expiry Condition

This decision should be revisited when:
- The five-aspect model proves too fine-grained (frequent need to run all five together suggests merging)
- A new aspect emerges that doesn't fit the five cards (e.g., performance, security) requiring reorganization
- Skills remain unused individually (usage metrics show cards only invoked via router)

If none triggered by 2027-09-29, review anyway.
