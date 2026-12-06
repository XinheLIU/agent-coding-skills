---
name: acs-challenge-approach
description: Use when a user-owned decision blocks an idea, plan, design, triage brief, or decision ticket.
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:31+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Challenge Approach

Last updated: 2026-10-23

## Context contract

```yaml
context:
  requires: [decision.open_question]
  retrieves: [decision.existing_answers]
  produces: [decision.user_answer]
  updates: []
  invalidates: [context.answer_dependents]
  handoff_to: [domain_owners]
```

Shared semantics: [shared protocol](../../resources/protocols/skill-declarations.md#skill-declarations); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Apply their memory ownership and save-before-handoff rules; existing authorization persists. For human reports or review feedback, use [Presenter](../../resources/protocols/presenter.md); source records retain authority.


1. Inspect the available context until every remaining blocker is a decision rather than a discoverable fact.
2. Follow the [questioning protocol](../../resources/protocols/questioning.md): classify candidates, ask only the settled-prerequisite frontier, and lead with a recommendation and its trade-off.
3. Reflect each answer as a concrete decision and correct it immediately if the user disagrees.
4. Stop when every decision required by the caller's completion criterion is resolved. Return confirmed decisions and genuinely open questions to the caller, which owns persistence and implementation.

## When NOT to use

- For production-readiness code review, use [acs-review-code-quality](../../resources/skills-src/test/review/acs-review-code-quality/SKILL.md) (reference procedure; capability not installed).
- For unsettled flows, wireframes, or interaction states, use [acs-design-interaction-flow](../../resources/skills-src/design/ux/acs-design-interaction-flow/SKILL.md) (reference procedure; capability not installed).
- For product-demand evidence grading (explicit invocation only), use [acs-validate-demand](../../resources/skills-src/plan/acs-validate-demand/SKILL.md) (reference procedure; capability not installed).
