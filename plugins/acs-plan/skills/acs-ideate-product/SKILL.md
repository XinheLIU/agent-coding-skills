---
name: acs-ideate-product
description: Route a product effort to the right next step. Use when the user has an idea, feature request, existing codebase, request for user stories from code, existing-product improvement, or stalled discovery effort and it is not obvious which question is still open.
disable-model-invocation: true
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:24+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Ideate Product

Last updated: 2026-12-05

## Context contract

```yaml
context:
  requires: [product.request]
  retrieves: [product.relevant_context, product.open_questions]
  produces: [product.route_proposal]
  updates: []
  invalidates: []
  handoff_to: [coordinator]
```

Shared semantics: [shared protocol](../../resources/protocols/skill-declarations.md#skill-declarations); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Apply their memory ownership and save-before-handoff rules; existing authorization persists. For human reports or review feedback, use [Presenter](../../resources/protocols/presenter.md); source records retain authority.


Product ideation has two lanes: greenfield creation and existing-product improvement. Most
efforts fail by skipping the earliest unanswered question, not by answering one badly.

```text
Greenfield:
1. Is the demand real?      →  acs-brainstorm → acs-validate-demand
2. What is the solution?    →  acs-shape-solution          (key artifact: target experience)
3. What are the commitments?→  acs-define-outcomes         (verifiable promises + deferred intent)

Existing product:
1. What exists today?       →  acs-map-current-product      (key artifact: current behavior)
2. Is the improvement real? →  acs-validate-demand          (active-product evidence)
3. What changes and proves done? →  acs-define-outcomes     (ADDED / MODIFIED / REMOVED + verification)

Optional: acs-design-experiment — resolve a named uncertainty cheaply before committing
```

This skill diagnoses which question is actually open and routes there. It owns no artifact of
its own and writes no analysis — every substantive output belongs to the skill it routes to.


## Boundaries

Routing only. Do not perform the analysis yourself: no demand classification, no user stories,
no feature triage. If you find yourself writing content for a downstream artifact, invoke that
skill instead. Route away from product when there is no user-visible outcome, such as a pure
architecture refactor or code-quality cleanup.

---

## Step 1: Read shared product knowledge

Read [the product memory contract](../../resources/protocols/product-memory.md), `docs/agents/memory.md`, and configured run recovery entry. Resolve the durable `product.html` and working `discovery.html` through their pointers; read legacy documents when those remain canonical. Follow relevant record anchors and inspect their evidence, authority, coverage, and review state. This skill reads records and routes; it does not update product findings.

| Knowledge needed | Ready when |
| --- | --- |
| Problem and persona | Specific job, struggle, context, and desired outcome established |
| Current capabilities | Relevant behavior and assessed coverage have source evidence; unassessed surfaces remain explicit |
| Demand assessment | The scoped claim has sufficient evidence and a Green verdict, with no unresolved contradiction that undermines it |
| Solution and journeys | Proposed stories, first-use moment, and necessary scenarios are established |
| Scope space | Primary scenario, product form, and data grade are resolved and coherent |
| Commitments | Every capability carries a commitment level, `reduced` ones name their depth and lost capability, and `excluded` ones cite a constraint |
| Increment scope | Evidence-backed behavior delta, acceptance, edges, and measurement are established |
| Risks | Relevant failure scenarios and mitigation decisions have been assessed |
| Durable intent / PRD | Accepted conclusions are promoted; unresolved questions and their blocking effects remain explicit |

Readiness is about the relevant records, not whether a skill ran or a file/section exists. A partial standalone analysis can answer the needed question; a polished report with disputed evidence cannot. Route on shared open questions and materially stale conclusions, regardless of which skill raised them.

If a Green demand assessment or accepted scope exists only in working memory, route to `acs-write-prd` for promotion before continuing. If routing and an unambiguous destination are absent, recommend `acs-init-context` before persistence; existing evidence can still support an in-conversation diagnosis.

## Step 2: Diagnose the open question

Route on the **earliest** stage that is not yet closed. Skipping forward is the failure mode
this skill exists to prevent.

Existing-product routing overrides the greenfield table:

| Situation | Route to |
| --- | --- |
| "What does this codebase/app do?" or "write user stories from this codebase" | `acs-map-current-product` |
| "Improve/iterate/refine this existing app" and affected current behavior is not evidenced | `acs-map-current-product` (next: `acs-define-outcomes`) |
| Existing-product improvement with weak or disputed evidence | `acs-validate-demand` using active-product evidence (next if Green: `acs-define-outcomes`) |
| Existing-product improvement with baseline and evidence already clear | `acs-define-outcomes` |
| Existing-product improvement but solution shape is unclear or unduly constrained | `acs-shape-solution` first, then `acs-define-outcomes` |
| Architecture refactor, cleanup, or internal redesign with no user outcome | `design/technical/acs-design-architecture` (design or brownfield review) |

| Situation | Route to |
| --- | --- |
| No candidate idea, exploring a space | `generate-product-ideas` |
| Idea exists, the struggle isn't articulated | `acs-brainstorm` |
| Struggle named, demand unproven or disputed | `acs-validate-demand` |
| Demand just graded Green, nothing in the tracked layer yet | `acs-write-prd` (early mode), then `acs-shape-solution` |
| Demand verdict Green, no solution shape | `acs-shape-solution` |
| Solution shape exists, outcomes not committed | `acs-define-outcomes` |
| Specific assumption needs cheap validation before committing | `acs-design-experiment` |
| Current product mapped, increment undefined | `acs-define-outcomes` |
| Outcomes defined, risks unexamined | `acs-run-premortem` |
| Accepted conclusions are unpromoted, or the PRD needs reconciliation after an increment | `acs-write-prd` to extend it |
| Demand evidence is assumption-only | back to `acs-validate-demand` |
| A scope change was accepted in premortem | `acs-define-outcomes` to update outcome contracts |
| Effort shipped but its PRD was never written | `acs-write-prd`, or `acs-sync-context` for the wider sweep |

Two cases override the table:

- **User asks to skip a stage.** State which question is still open and what it costs to
  proceed without it, then follow their decision. They may have evidence outside the artifacts.
- **A stage looks complete but its evidence is weak.** An artifact can exist and still not close
  its question — an assumption-only demand assessment, proposed journeys with no first-use moment, a
  commitment set that needs an "and also" to describe. Route back rather than forward.

## Step 3: Report and hand off

State the diagnosis in three lines, then invoke the skill:

```text
Stage:    [Greenfield demand/solution/scope or Existing-product baseline/validation/increment]
Open:     [the specific question that is not answered]
Evidence: [which artifacts exist and what they establish]
→ /[skill-name]
```

Hand off once. Do not chain multiple skills in one turn — each stage produces a decision the
user should see before the next stage consumes it.

---

## Support skills

Available at any stage, outside the three-stage line:

- `acs-research` — trace a claim to primary sources when evidence is disputed
- `acs-engineer-domain-model` — resolve vocabulary when terms are used inconsistently
- `acs-explore-unknowns` — use instead of this router when the route spans more than one session

## Key Principles

- The questions in each lane are ordered because each answer is an input to the next. A solution
  designed against unvalidated demand, or an increment scoped without a baseline, is precise and wrong.
- Route to the earliest open question, not the most interesting one.
- An artifact existing is not the same as its question being closed. Check the evidence.
- This skill's output is a route, not an analysis. Producing content here means the routing
  failed.
