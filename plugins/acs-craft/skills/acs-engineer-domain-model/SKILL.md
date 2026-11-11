---
name: acs-engineer-domain-model
description: Use when domain terms conflict, code disagrees with the stated model, or a hard-to-reverse trade-off needs an ADR.
derived: true
generator: scripts/build-plugins.py
source_commit: 348af1fa8dcd303fb92265a17e36ddd7febaf0d8
generated_at: 2026-11-11T13:39:59+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Engineer Domain Model

Last updated: 2026-10-23

## Context contract

```yaml
context:
  requires: [design.domain_question]
  retrieves: [system.terminology, design.relevant_decisions, change.requirements]
  produces: [design.domain_model, design.decision_records]
  updates: [system.terminology, design.applicable_decisions]
  invalidates: [context.term_dependents, design.contract_dependents]
  handoff_to: [design, implementation]
```

Shared semantics: [shared protocol](../../resources/protocols/skill-declarations.md#skill-declarations); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Domain results and proposed transitions use those contracts; existing authorization persists.


Read the configured `CONTEXT.md` or `CONTEXT-MAP.md`, relevant ADRs, and the product document resolved through memory/state pointers (`product.html#prd`, or a canonical legacy PRD) for candidate terms. Challenge overloaded terms with concrete scenarios and compare claims against code.

Update the glossary as soon as a term is resolved. Keep it implementation-free:

```markdown
## <Canonical term>
<Precise domain meaning and invariants.>
Not: <explicitly rejected synonyms or meanings>.
```

Offer an ADR only when the decision is hard to reverse, surprising without context, and selected through a real trade-off. Record context, decision, alternatives, consequences, and status. Create memory lazily and update its date; do not use the glossary as a spec or scratchpad. Resolved vocabulary and ADRs feed `build/acs-plan-delivery` for ticket readiness and `build/acs-implement` for execution; hand control back to the stage that raised the term.
