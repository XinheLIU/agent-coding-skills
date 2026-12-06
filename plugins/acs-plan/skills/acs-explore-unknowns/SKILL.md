---
name: acs-explore-unknowns
description: Use when a multi-session effort has a known destination but an unclear route or independent unresolved decisions.
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:24+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Explore Unknowns

Last updated: 2026-10-23

## Context contract

```yaml
context:
  requires: [change.objective]
  retrieves: [change.requirements, design.relevant_decisions]
  produces: [change.decision_tickets]
  updates: [run.decision_map]
  invalidates: [run.dependent_plans]
  handoff_to: [design, delivery_planning]
```

Shared semantics: [shared protocol](../../resources/protocols/skill-declarations.md#skill-declarations); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Apply their memory ownership and save-before-handoff rules; existing authorization persists. For human reports or review feedback, use [Presenter](../../resources/protocols/presenter.md); source records retain authority.


Wayfinding resolves broad uncertainty. For accepted scope that needs delivery slices and specific design blockers, use [acs-plan-delivery](../../resources/skills-src/build/acs-plan-delivery/SKILL.md) (reference procedure; capability not installed); share existing decision tickets between the two skills.

## Chart

1. Read shared memory and relevant domain context, including the effort PRD when present. Extract the destination, fixed scope, and explicit exclusions.
2. Use `acs-challenge-approach` until destination and scope are concrete enough to distinguish an in-scope decision from an unrelated question.
3. Write `<effort>/map.md` with Destination, Decisions so far, Open decisions, and Out of scope.
4. Propose one addressable decision ticket per consequential open question, reusing canonical identity and parent change. Preserve existing tracker homes; new local tickets live in tracked Change Context. Each records domain status, `depends_on`, scope, question, and accepted answer/evidence. Claims remain Run Context through the coordinator.
5. Use `acs-draw-portfolio-dag` to regenerate `roadmap.md` and `roadmap.html`. Charting is complete when every open decision is represented once and every dependency is either an edge or an explicit external blocker.

## Resolve

Work one frontier ticket per session unless the user authorizes independent tickets to run concurrently. Have the coordinator acquire the exclusive claim before work; retain the accepted answer, rationale and revisions in the decision ticket, and keep only a linked summary in `map.md`. Turn newly exposed uncertainty into tickets, then regenerate both roadmap views.

The map is complete when no in-scope open decision remains. Hand canonical decision/requirement references and consumed revisions to `build/acs-plan-delivery`; implementation requires a separate request or an explicit scope change.
