---
name: acs-sync-context
description: Use when repository or workspace documents need an audit, or routing, domain context, plans, working memory, or the code index have drifted.
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:29+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Sync Context

Last updated: 2026-12-05

## Context contract

```yaml
context:
  requires: [repository.documents]
  retrieves: [context.configuration, context.changed_premises, run.state, change.completion_evidence]
  produces: [context.document_classification, context.drift_findings]
  updates: [context.routing, run.state, change.decision_records]
  invalidates: [context.affected_dependents, run.expired_working_memory]
  handoff_to: [domain_owners, coordinator]
```

Shared semantics: [shared protocol](../../resources/protocols/skill-declarations.md#skill-declarations); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Domain results and proposed transitions use those contracts; existing authorization persists.


Use the [protocol](../../resources/protocols/skill-declarations.md) and [document layout](../acs-init-context/references/canonical-doc-layout.md) for routing, freshness, ownership, and retention, [context placement](../../resources/protocols/context-placement.md) for which root holds each record, and [the census procedure](references/document-census.md) for inventory, effort verdicts, and why-extraction. Configuration is relevant context, not a precondition: absent routing, inspect explicit sources read-only and use `acs-init-context` when a repair needs routing.

## Modes

- **Fast**: narrow the census boundary to changed paths, report scoped findings, claim no completeness. Stops after step 3.
- **Full**: account for every document in the boundary, then reconcile affected domain context, active runs, optional indexes, and completion retention.
- **Workspace**: Full mode across a workspace — its root, each listed project in scope, and each work root — scanned and accounted per root. Every row carries a placement, misplaced rows become `RELOCATE`, and the two-way pointers are checked. The user names the projects in scope, or all listed projects.

Steps 1 through 4 are read-only in every mode; Fast mode writes nothing. An inventory-only request is Full mode declined at step 5.

Cleaning up a messy document tree is Full mode; cleaning up context spread across several repositories or monorepo boundaries is Workspace mode, which needs the workspace index from `acs-init-context` workspace mode. When a repository has no routing, run `acs-init-context` first: the census reads its confirmed not-context rules, and the retention verdicts rest on its confirmed window. Without them, every exclusion and every `EXPIRE` here would be a per-run guess.

## 1. Scope and baseline

State the mode, the baseline, and the census boundary in one sentence. In Workspace mode, name each root with its own baseline.

Use a requested revision/range, merge, release, or last successful sync as the baseline. A document date cannot establish freshness. Record relevant source revisions and environment.

## 2. Census

Account for every tracked `.md` and `.html` file in the boundary, and every run directory under the configured work root as one row each. Each lands in exactly one classification row, or inside one named exclusion rule carrying its file count. Read the configured `## Not context` rules before deriving any.

Complete when classified rows plus excluded counts equal the scan count for each scan, stated explicitly, with no row implied by "etc." In Workspace mode the scans and the arithmetic are per root.

## 3. Classify

Give each row a memory class, a disposition, its evidence, and its owner, using the two axes in the layout guide. Every `NOT-CONTEXT` row names its reason code. In Workspace mode each row also carries its placement; a record whose readers do not match its root — a shared rule kept in one project, a workspace record only one project relies on, one fact held in two roots — gets `RELOCATE` with `current → target`.

Class follows role, not location. A tracked, committed execution plan under `docs/` or the repository root is Working Memory that was misfiled, and retention applies to it.

Current-state architecture, conventions, and runbooks may explain present truth with executable evidence; do not delete them just because code also describes structure. Historical decisions retain their prior verdict and rationale; historical state descriptions that no longer reflect present truth are retired via `EXPIRE` (with ADR extraction when decision rationale is present). Changing a premise marks only materially affected dependents `needs review`; route reassessment to their owner instead of silently rewriting another domain's judgment.

After assigning each row's class and disposition, populate the `Citations` column using the citation scan in the [census procedure](references/document-census.md#citation-scan). A row with zero inbound citations from living tracked files defaults to `COMPACT`, not `OK`, unless the operator names the living record that makes full retention necessary. A workspace record's citations sum across every scanned project; when a listed project was not scanned the count is `incomplete`, and an incomplete count never defaults a row to `COMPACT`.

Fast mode reports here and stops.

## 4. Decide effort state

Give each Working-class row `COMPLETE`, `PARTIAL`, `ONGOING`, or `ABANDONED` from the evidence ladder in the census procedure. A document's own checklist is not evidence of its state. `PARTIAL` and `ONGOING` rows keep their documents; name what remains and route it to its owner.

Also inspect every `CHANGES`-class row associated with a `COMPLETE` or `PARTIAL` effort; apply the transcript-vs-record check from the [census procedure](references/document-census.md#effort-state) to assign `COMPACT` or confirm `OK`.

## 5. Confirm the plan

Persist the census to `<work-root>/<effort>/context-census.md`, then present scope, exclusions, rows grouped by disposition with the destructive groups last and expanded, the close, and one question per disposition group.

At this step, and only in Full mode, repair broken links and stale paths within this skill's ownership without asking, listing each as applied — [ordinary factual updates need no approval](../../resources/protocols/presenter.md#review-reconciliation). Every other non-`OK` group gets its question here, naming exact paths: an `UPDATE` that changes an assertion rather than a reference, `STRUCTURAL`/`MISSING` that creates files, and `MOVE`, `PROMOTE`, `RELOCATE`, `COMPACT`, `DELETE`, and `EXPIRE` that move or remove them. A row whose path is untracked is marked unrecoverable in the presentation; a tracked deletion survives in history, an untracked one does not. Existing explicit authorization for a named action persists and is not re-requested.

Complete when the user has confirmed, amended, or declined each group. Declining ends the run with the census as the deliverable. A non-interactive run stops here, records the unconfirmed plan as an open question, and applies nothing destructive.

## 6. Extract the why

For every confirmed `PROMOTE`, `EXPIRE`, or `COMPACT` row, separate rationale from procedure, write one ADR per decision and one changelog line linked to the release reference, then verify a reader can answer why the repository is shaped this way with the source unavailable. Incomplete extraction leaves the row unexpired or uncompacted. A `COMPACT` row may not proceed unless either (a) no decision rationale is present, or (b) any present rationale has been recorded in an ADR.

## 7. Full-mode checks

- Each active run has one configured recovery entry with canonical change/task references, one useful next action, blockers and required revisions. An internal scheduler file is linked detail, not a second next-action or ticket-status source.
- Claims and shared writes follow serialized reconciliation. Repeated contributions with unchanged evidence create no duplicate records.
- Proposed records required for review or downstream work already live in Persistent Memory; persistence does not imply acceptance.
- Review decisions bind actual feedback to subject, revision and scope; exact reviewed content/assets remain retrievable and duplicate feedback is a no-op under [Presenter](../../resources/protocols/presenter.md).
- In Workspace mode, each listed project's `Workspace` row and the index name each other, listed paths exist, and remotes match each clone's `origin`; drift is an `UPDATE` on the routing row.
- Generated views can be rebuilt from declared sources. Query an enabled code index against source or refresh it using its recorded command.
- Product HTML is a semantic source under [the Product contract](../../resources/protocols/product-memory.md), not a generated view; preserve record IDs, authority, and active review findings.
- Design acceptance preserved consequential rationale under [the Design contract](../../resources/protocols/design-memory.md), independently of component documentation.
- Final verification identifies criteria, code/diff revision, environment, failures, omissions, and release references where applicable.

A check that would change Persistent content or remove a file is a finding, not an action: collect these into one supplementary group and confirm it under the step 5 rule before step 8. Refreshing a derived view by its recorded command and repairing the recovery entry need no confirmation.

## Completion retention

Follow the protocol's retention gate. Retain the canonical ticket/spec, required proposals, accepted designs/contracts, exact reviewed content, consequential and review decisions, verification summaries (criteria, revision, environment, failures) and release summaries in Persistent Changes. Reconcile applicable Persistent Current. Verify all essential links and rationale with the run directory unavailable before removing execution plans, raw outputs, claims, temporary excerpts, or handoffs. A tracked spec does not become disposable on implementation. Nothing leaves the work root on the basis of a row it never appeared in.

Working Memory past the configured retention window is presumed abandoned and may be expired once its unique durable facts are promoted and the user confirms. Age authorizes that decision; it does not waive promotion.

## 8. Apply, verify, report

Apply confirmed actions. A `RELOCATE` follows [the relocation steps](../../resources/protocols/context-placement.md#relocation), and each repository's changes land on a branch in that repository. Return domain findings to their owners; absent a specialized skill, the active agent can perform competent domain work under its contract. Ask only for actions outside existing authorization, naming the concrete proposed change.

The report lists each written ADR and changelog line beside the row it was extracted from; the uncommitted diff is the acceptance surface for that extraction. For an unrecoverable row, present the extraction and wait for acknowledgment before removing the source: the step 5 confirmation authorized the removal on the condition that extraction succeeded, and only the user can judge that for content no history will hold.

Preserve unrelated and user-authored records, update Markdown dates, and verify changed references. Record the retention outcome as a Persistent Changes entry naming what was removed and on what basis. Report applied, deferred, and still-blocked findings with scope and evidence.

In Full mode, generate the HTML companion view using [the sync template](references/context-sync-template.html) at `<work-root>/<effort>/context-sync-YYYY-MM-DD.html` after actions are applied. The view shows the census, confirmed plan, and ADR extraction mapping. Run [the validator](../../resources/skills-src/authoring/scripts/validate-report-html.py) with `--version-only` and fix any errors.

Synchronization is complete only when all applied actions are verified and retained change records survive cleanup with removed sources unavailable. No commit is implied.
