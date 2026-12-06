---
name: acs-verify-design-fidelity
description: Use when implementation is complete and you need to verify that code follows accepted design decisions (ADRs, module boundaries, contracts, patterns).
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:26+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Verify Design Fidelity

Last updated: 2026-11-11

## Context contract

```yaml
context:
  requires: [design.accepted_decisions, design.module_contracts, source.implementation]
  retrieves: [design.architecture_decisions, design.interface_rules, design.invariants, design.patterns, verification.latest_evidence, source.diff, change.requirements]
  produces: [verification.design_fidelity_findings]
  updates: [verification.design_compliance_evidence]
  invalidates: [design.implementation_alignment]
  handoff_to: [refactoring, design_architecture, design_modules, design_contracts, implementation]
```

Shared semantics: [memory and handoff protocol](../../resources/protocols/skill-declarations.md); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Save domain records, including proposed review inputs, in Persistent Memory before formal review or dependent handoff. Run recovery belongs to Working Memory. For human-facing reports and review feedback, use [Presenter](../../resources/protocols/presenter.md); views carry source revisions and never own domain facts.

Follow the [review evidence gate](../../resources/protocols/engineering-memory.md#review-evidence-gate): **If you cannot quote the motivating line, the finding is unverified**. Inspected `file:line` with verbatim source text; confidence ≤ 5/10 for unquoted claims; never invent quotes or line numbers.

## What this skill does

Verifies that implemented code follows accepted technical design decisions. This is a **post-implementation verification** that checks design compliance, not a pre-build design assessment.

**In scope:**
- ADR constraint enforcement (design decisions from `docs/adr/*.md`)
- Module boundary compliance (responsibilities and dependency rules from MOD section)
- Contract/invariant enforcement (pre/postconditions, invariants from CON section)
- Design pattern implementation (named patterns from ARC/MOD sections)
- Layer separation (if explicitly defined in design)

**Out of scope:**
- Static requirement wiring → `acs-trace-requirements` (TRC)
- Code bugs and defects → `acs-review-code-quality`
- Test coverage gaps → `acs-analyze-test-gaps`
- Behavior preservation → `acs-refactor-code`
- UX design verification → future enhancement

## Procedure

### 1. Scope and baseline

State the verification scope (files/modules assessed), design baseline (`technical-design.md` revision), and code baseline (commit/branch).

Read `docs/design/technical-design.md` to identify:
- ADRs referenced in `## Architecture (ARC)` → `### Decisions` section
- Module definitions in `## Modules & Interfaces (MOD)` → `### Target` section
- Contracts/invariants in `## Contracts & Correctness (CON)` → `### Target` section
- Named patterns mentioned in ARC or MOD sections

If technical-design.md doesn't exist or has no accepted sections, verify against ADRs in `docs/adr/` and `docs/changes/<change-id>/decisions/` directly.

### 2. Five verification checks

Apply [verification checks](references/verification-checks.md) in five categories. For each design item, produce one finding row with status `FOLLOWED` | `VIOLATED` | `PARTIAL` | `UNVERIFIABLE`.

**A. ADR Constraint Verification**

For each ADR with implementation constraints:
- Read the ADR's Decision and Consequences sections
- Identify concrete implementation constraints (e.g., "all database writes use Repository pattern", "authentication via middleware only")
- Inspect affected code for constraint enforcement
- Quote actual code evidence: `file:line` + verbatim text
- Status: FOLLOWED (constraint enforced), VIOLATED (constraint broken), PARTIAL (enforced in some places but not others), UNVERIFIABLE (cannot determine from code inspection)

**B. Module Boundary Verification**

For each MOD-n module definition:
- Check stated responsibilities match actual code locations
- Verify dependency direction rules (no reverse dependencies, no circular imports)
- Check for boundary violations (module A directly accessing module B's internals when interface exists)
- Verify interface contracts exist where specified

**C. Contract and Invariant Verification**

For each CON-n item:
- Identify the invariant or pre/postcondition
- Check code for enforcement (assertions, guards, validation at entry points)
- Verify error semantics match design (error types, handling paths)
- Check trust boundary enforcement

**D. Design Pattern Verification**

For each named pattern (repository, factory, observer, adapter, etc.):
- Check pattern is implemented correctly per its canonical structure
- Verify it's not partially implemented or inconsistent
- Check pattern is used where design specified

**E. Layer Separation Verification** (only if layers explicitly defined)

If design documents define layers (e.g., presentation/business/data, or product/business/foundation):
- Check each module is in its declared layer
- Verify layer dependency rules (higher layers depend on lower, not reverse)
- Check for layer-skipping violations

### 3. Findings ledger

For each finding, record:

| Field | Content |
| --- | --- |
| ID | FND-FID-n (sequential) |
| Sev | P0 (critical design violation) / P1 (important) / P2 (minor) |
| Conf | Confidence N/10 with rationale |
| Design Item | ADR-n, MOD-n, CON-n, or pattern name |
| Finding | One-sentence statement of divergence |
| Evidence | `file:line` with verbatim quote showing violation or missing enforcement |
| Status | open / routed / resolved |
| Routed to | design_architecture, design_modules, design_contracts, refactoring, or implementation |

### 4. Verdict

Apply verdict rules:

- **ALIGNED**: No P0 violations, ≥80% of checked items status FOLLOWED
- **DIVERGENT**: P0 violations exist OR 50-80% of checked items show violations/partial
- **CRITICALLY DIVERGENT**: Multiple P0 violations OR core architectural decisions violated

State next action: specific next step (fix violations, revise design, document exceptions)

### 5. Write report

Create `docs/changes/<change-id>/verification/design-fidelity.md` following the [output format](references/verification-checks.md#output-format).

## Completion criteria and hard rules

- Every finding quotes actual code: `file:line` + verbatim text
- Unquoted findings: confidence ≤ 5/10, appendix only, excluded from verdict
- Findings categorized: ADR / MOD / CON / Pattern / Layer
- Summary table: Total / Followed / Violated / Partial / Unverifiable per category
- Verdict: ALIGNED | DIVERGENT | CRITICALLY DIVERGENT with rationale
- Next action: concrete single next step
- Report path returned to caller

## Relationship to other verification skills

| Skill | Question it answers | When it runs |
| --- | --- | --- |
| `acs-technical-design` | Is the design ready to build? | Before implementation |
| `acs-trace-requirements` (TRC) | Is everything wired up? | After implementation |
| **`acs-verify-design-fidelity`** | **Does code match design?** | **After implementation (manual)** |
| `acs-review-code-quality` | Is code correct and maintainable? | Before merge |

**vs. TRC:** TRC verifies static reachability (requirement → entry → module → contract → test). Design fidelity verifies design decisions are followed.

**vs. Code Review:** Code review finds bugs and code smells. Design fidelity checks compliance with accepted design.

**vs. Sync Context:** Sync checks document drift. Design fidelity checks code-to-design alignment.

## When to invoke

This is a **manually invoked verification gate**. Typical scenarios:

1. After feature implementation completes (before PR merge)
2. After refactoring that touched multiple modules
3. Before a release to verify architectural integrity
4. During code review when design alignment is questioned
5. When onboarding to understand design vs. reality gaps
6. After discovering design drift to assess scope

Not invoked automatically. User decides when verification is needed.

## Handoff relationships

Findings route by type:

```
P0 design violations → [design_architecture] or [design_modules] (design needs revision)
Module boundary violations → [acs-refactor-code] (code needs restructuring)
Missing invariant enforcement → [acs-implement] (code needs fixes)
Pattern implementation issues → [acs-refactor-code] or [implementation]
Unverifiable items → [acs-sync-context] (design docs need clarification)
```

After routing, retain finding identity and link to the resolution.
