---
protocol: acs:skill-declarations
version: 1.6.0
status: stable
canonical: https://github.com/XinheLIU/agent-coding-skills/blob/main/system/protocols/skill-declarations.md
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:29+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Shared Context Protocol

Last updated: 2026-12-05

This is the suite's canonical lifecycle, identity, ownership, and handoff contract. Domain contracts specialize artifact meaning; workflows coordinate execution. It applies to standalone skills as well as composed workflows.

## Two memories and a Presenter

| Memory | Scope and records | Retention |
| --- | --- | --- |
| Working Memory | One run: recovery checkpoint, next action, blockers, execution steps, claims, exploratory drafts and raw outputs | May persist across sessions. Remove after the run ends and required records are reconciled, or — past the configured retention window — after unique durable facts are promoted and the user confirms |
| Persistent Memory | Across runs: Intent, Current, Changes as defined below | Keep addressable records and necessary history in canonical homes |

Persistent records have three purposes, not three additional storage layers:

- **Intent**: mission, vision, principles, non-goals.
- **Current**: evidenced behavior, applicable design rules, system boundaries and operational constraints, with relevant revision/environment.
- **Changes**: canonical tickets/specs, proposed or accepted designs/contracts, decisions, verification and release evidence.

Three questions decide where a record belongs:

1. Serves only this run's continuation, with no independent value after it ends → Working.
2. A later task, collaborator, or decision will reference it → Persistent, with an explicit domain status (`proposed`, `accepted`, `rejected`, …).
3. Reconstructible entirely from already-recorded sources → a derived view, not memory.

Working may be saved to disk; Persistent does not mean accepted or implemented. Save a proposal with `proposed` status before formal review, cross-run handoff, or downstream reliance, with timing governed by [Phase boundaries](../../../resources/protocols/context-coordination.md#phase-boundaries). Record domain status separately from retention and freshness.

Classify records by ownership and future use, never by file extension or directory. A file may contain several Persistent purposes. `product.html` owns canonical product records; accepted prototypes own design intent and exact visual content. Preserve their versions and necessary assets. Code, schemas, tests and configuration establish executable facts; accepted intent does not establish shipped behavior.

Location does not establish class in either direction. A tracked execution plan, task breakdown, or dispatch checklist outside the work root is Working Memory that was misfiled, and retention applies to it; a canonical ticket or spec inside a work root remains Persistent Changes.

Placement is a separate attribute. [Context placement](../../../resources/protocols/context-placement.md) decides which root holds a record — a run, a project, or a workspace that several projects share — by the narrowest root containing every reader expected to rely on it. Placement never changes class: a decision placed in a workspace is still Persistent Changes, and Working Memory stays Working in any work root.

The [Presenter](../../../resources/protocols/presenter.md) organizes Human Review Views from referenced records. Reports, HTML companions, roadmaps and code indexes are derived views, not a third memory or independent fact source. A view may show explicitly labelled Working information; every unique domain conclusion needed for review or later work must first reach Persistent Memory. Rebuild views from declared sources; validate generated indexes against code. A reviewed view retained as decision evidence belongs to Persistent history, not another current source.

Keep established HTML and Markdown formats; no synchronized Markdown twin of canonical HTML is required. `Last updated` is documentation metadata, not proof of freshness.

## Memory boundary enforcement

### Directory discipline

| Memory | Allowed roots | Detection |
|--------|---------------|-----------|
| Working | `.scratch/`, `<work-root>/<run-id>/`, explicitly configured working directories — under the project or workspace root that owns the run | Gitignored, removed after retention window |
| Persistent | `docs/`, `system/`, root-level project files, explicitly configured canonical homes — at a project root, or at the workspace root for records several projects rely on | Version-controlled, retained per domain rules |
| Presenter | Derived into `.scratch/presenter/`, `docs/changes/<id>/*.html` (dated or `view-kind="living"`), any path marked `view-kind` | Rebuildable from declared sources |

### Cross-boundary reference rules

**Working → Persistent:** Allowed. Working consumes persistent records with consumed-revisions bindings.

**Working → Working:** Allowed within same run, use relative paths. Cross-run requires promotion to Persistent first.

**Persistent → Persistent:** Allowed. Use relative links, maintain stable IDs across versions.

**Persistent → Working:** Prohibited. Persistent records must not depend on disposable state. Use `needs review` + question record to block dependent work until input is promoted.

**Presenter → any memory:** Presenter reads both but owns neither. Always declares source records and revisions.

**Any → Presenter:** Links to presenter views are informational only (for human reading). Never make presenter output a required input; always link canonical sources.

**Across roots:** A project record and a workspace record may reference each other with a qualified reference and consumed revision under [references across roots](../../../resources/protocols/context-placement.md#references-across-roots). A project never stores a copy of another root's record. The rules above hold across roots unchanged; Persistent → Working stays prohibited.

### Misfiling detection

Indicators a record is misfiled:

**Working misclassified as Persistent:**
- Execution checklist in version-controlled docs/ (should be in .scratch/<run-id>/state.md)
- Temporary analysis in docs/ with no citation from canonical records
- Draft with status markers but no persistent ticket ID

**Persistent misclassified as Working:**
- Accepted decision ADR in .scratch/ (should be docs/adr/)
- Canonical spec in working directory referenced by downstream skills
- Product/design HTML record in .scratch/ that tracks link to

**Misplaced across roots** (when a workspace is configured):
- The same convention, glossary term or decision copied into several projects (one workspace record, referenced)
- A workspace record that only one project relies on
- A cross-project change whose status lives in a project's child record instead of the workspace parent

**Correction:** Reclassify immediately, update references, record the repair reason. A misplaced record is relocated, not reclassified; see [relocation](../../../resources/protocols/context-placement.md#relocation).

## Wiki link syntax

In agent-facing Markdown files (specs, tickets, ADRs, design docs, .scratch/ state), use wiki link syntax for easier navigation:

```markdown
[[record-id]]           → links to #record-id in same file
[[file#record-id]]      → links to file.md#record-id
[[path/to/file#id]]     → explicit relative path
```

**Scope:** docs/changes/\*/spec.md, ticket.md, docs/adr/\*.md, docs/design/\*.md (not .html), .scratch/\*/\*.md

**NOT in:** SKILL.md frontmatter (keep explicit YAML), HTML files (use `<a href="#id">`), protocol files (use explicit relative links), README.md or public-facing docs (standard Markdown only)

**Resolution rules:**
1. `[[id]]` without `/` or `.` → search for `id=` or `# id:` or `<article id="id">` in current file
2. `[[filename#id]]` → resolve filename relative to current file's directory, then to `#id` within it
3. `[[path/to/file#id]]` → explicit relative path
4. Validation: all wiki links must resolve within repository boundary

**Reference types:**
- **Same-document (inner):** Use `#anchor` or `[[anchor]]` for references within current file
- **Cross-document:** Use relative paths `../path/to/file.md#anchor` or `[[file#anchor]]`
- **Consumed revisions:** When a cross-document reference is a premise, add to consumed-revisions fence

## Repository configuration and resolution

`docs/agents/memory.md` records existing tracker locations, the work root, one run recovery entry, active-change selection, domain paths, product identity, optional index commands, and — when the project belongs to a workspace — a `Workspace` pointer. Every placement root keeps its own; paths in it and in skills are relative to the resolved project root. Defaults apply only when a home is not already established:

- Durable local changes: tracked `docs/changes/<change-id>/`.
- Working Memory: `<work-root>/<run-id>/`, default `.scratch/<run-id>/`. Preserve an existing effort/run ID.
- Recovery entry: `<work-root>/<run-id>/state.md` unless one existing entry (including JSON) is explicitly configured. Exactly one entry owns the next action, blockers and canonical references. Internal `execution.json` is linked from that entry and cannot become a second independent next-action or ticket-status source.
- Product: `docs/product/<product-slug>/product.html`.

The coordinator first resolves the project and any workspace under [placement resolution](../../../resources/protocols/context-placement.md#resolution). Within that project it resolves explicit user references first, then memory configuration and active-state pointers, then an unambiguous branch mapping. A branch or directory name never replaces an existing ticket ID. Ask when multiple candidates remain. Without configuration, read-only work can use supplied sources; use unambiguous existing homes or these defaults for authorized persistence, and use `acs-init-context` when routing remains ambiguous.

For a cold session: resolve change/task identity and canonical status; read the configured recovery entry's next action if present; load only the required and relevant optional records declared by the skill, including their evidence and active review findings. Absence of a prior skill's output does not require rerunning a pipeline when the substantive answer already exists. Missing substantive input blocks only dependent work.

## One change, multiple contributions

Use the same canonical ticket ID across Product, Design, Implementation, Testing, and Release. Requirements and acceptance criteria have one canonical spec, with stable requirement/criterion IDs. `spec` consumes an existing spec; only when none exists does it create requirements under [the Product contract](../../../resources/protocols/product-memory.md). Plans, tickets, designs, and tests reference criteria rather than copying normative text.

Technical contracts and accepted decisions remain separately addressable and link to the change. For independently deliverable slices, `tasks` creates child tickets with parent references and dependencies. Fine-grained execution steps are a Working Memory checklist, not a second ticket system. Preserve established trackers and their field spellings.

Canonical ticket status lives once: in the existing tracker, or in the local ticket record. A product roadmap ticket may itself be that record. Roadmaps and session state link to canonical status; any rendered status is a derived view labelled with its source revision. Child ticket status is distinct from parent status and does not automatically complete the parent.

## Relationships and freshness

Store forward relationships with the artifact; derive reverse references when needed:

| Field | Meaning |
| --- | --- |
| `depends_on` | Prerequisite record/ticket/contract, with consumed revision where material |
| `affects` | Behavior, surface, criterion, module, or environment changed or assessed |
| `supersedes` | Earlier decision or record replaced for a stated scope; keep its history |
| `status` | Domain-specific progress or decision state, using that domain's vocabulary |

In HTML, express these names as visible labelled links inside the record; in Markdown use labelled fields or existing frontmatter. Do not add a second metadata store. Requirement revisions, code commits or diff digests, document hashes, artifact digests, and environment/configuration versions are suitable consumed revisions; dates alone are not.

Freshness is separate from status: `current`, `needs review`, or `disputed`, with a changed-premise reference and affected scope. A completed ticket or accepted decision may need review without losing its historical status.

When a premise changes:

1. Record the new revision and delta.
2. Inspect dependents that consumed the relevant premise, including cross-domain consumers.
3. Mark materially affected conclusions `needs review`, naming the premise; where write authority is absent, create a linked review finding and notify the coordinator.
4. Route reassessment to the domain owner. Preserve prior decisions, evidence, and disputes.
5. Follow affected conclusions onward only where the premise matters; revalidate that scope and leave unrelated records current.

## Skill declarations

Every suite `SKILL.md` contains one fenced YAML block with all six list fields:

```yaml
context:
  requires: [change.requirements, design.relevant_decisions]
  retrieves: [system.affected_modules, operations.checks]
  produces: [change.implementation_evidence]
  updates: [run.execution_plan]
  invalidates: [verification.for_changed_code]
  handoff_to: [testing, code_review]
```

These are semantic selectors, not literal paths or mandatory skill names. Domain contracts resolve their artifact roles. `requires` names substantive inputs for the requested mode; `retrieves` names optional relevant context; `produces` names domain results; `updates` names owned records or proposed coordinated updates; `invalidates` identifies conclusions to assess, never permission to rewrite another domain's decisions; `handoff_to` names consumers, never automatic dispatch. Empty lists are valid. Apply only selectors relevant to the requested task; report missing input and its blocking effect.

Skills may be owners, record-level contributors, consumers, or transient operations. Ownership concerns facts and contribution authority, not exclusive ownership of an entire shared file. Keep domain reasoning, evidence interpretation, validation, and operational constraints inside the skill. Keep path/identity resolution, context assembly, runtime bindings, scheduling, claims, coordinated writes, freshness propagation, and cleanup in the coordinator. See [workflow coordination](../../../resources/protocols/context-coordination.md). Presenter owns reading order, visual comparisons and source/status display; domain skills retain conclusions, recommendations and evidence interpretation. Artifact retention follows the roles above and domain contracts; individual skills resolve paths through the coordinator rather than inventing their own memory formats.

## Handoff consumers

`handoff_to` uses the selectors below. The coordinator resolves each consumer to an available capability; a selector does not authorize dispatch. Context setup, synchronization, translation, and their compatibility router return control to `coordinator`.

| Selector | Consumer |
| --- | --- |
| `coordinator` | Runtime coordination and context routing |
| `domain_owners` | Owners of the affected records |
| `requesting_domain` | Domain that requested this operation |
| `product` | Product intent and requirements owner |
| `design` | Relevant design owner |
| `design.ux` | UX design owner |
| `design.technical` | Technical design owner |
| `design_architecture` | Architecture design capability |
| `design_modules` | Module design capability |
| `design_contracts` | Contracts and correctness design capability |
| `design_test_strategy` | Test strategy design capability |
| `trace_requirements` | Requirement traceability capability |
| `technical_design` | Technical design router and consolidation |
| `interaction_design` | Interaction design capability |
| `visual_design` | Visual design capability |
| `implementation` | Implementation owner |
| `delivery_planning` | Delivery planning capability |
| `testing` | Testing owner |
| `code_review` | Code review capability |
| `refactoring` | Refactoring owner |
| `operations` | DevOps / CI-CD owner |
| `release` | Release capability within Operations |
| `sync_context` | Context synchronization capability |
| `skill_validation` | Skill authoring validation capability |

## Domain ownership

| Domain | Owns / produces | Reads | Downstream evidence | Invalidated by |
| --- | --- | --- | --- | --- |
| Product | Problem, intent, priority, scope, requirements, criteria, product decisions | Persistent Intent, current capabilities, user evidence, constraints, feasibility | Change/spec IDs, criteria, boundaries, questions | Changed evidence, goals, behavior, feasibility |
| Design | UX/UI decisions, data/API/system/module contracts, alternatives, prototypes, warranted ADRs | Requirements, affected current state, patterns, constraints | Accepted decision/contract references, prototype sections, constraints | Requirements, shared contracts/tokens, architecture, disproved assumptions |
| Implementation | Decomposition, dependency/parallelization proposals, execution plan, code, implementation evidence | Change, accepted design, source/dependencies, criteria, checks | Revision/diff, surfaces, deviations, criterion references, verification needs | Requirements/design/dependencies, conflicting edits, failed verification |
| Testing | Expected-behavior coverage, tests, regressions, edge cases, failure history | Criteria, contracts, code, regression surface, environment | Criterion → test/evidence → revision mapping, failures, omissions, readiness | Relevant requirements, contracts, code, tests, environment |
| Refactoring | Preservation constraints, structural assessment, debt decisions, before/after evidence | Invariants, dependencies, accepted behavior, tests, rationale | Structural delta, preservation evidence, state/ADR amendments | Broken invariants, behavior/dependency changes, invalid baseline |
| DevOps / CI-CD | Environment, build/deploy config, constraints, migration/release/rollback decisions and evidence | Change, verified artifact/revision, CI, topology, contracts | Artifact, environment, gates, migration, observability, rollback references | Artifact/config/runtime/topology/migration/production-condition changes |

Load [Product](../../../resources/protocols/product-memory.md), [Design](../../../resources/protocols/design-memory.md), [engineering and verification](../../../resources/protocols/engineering-memory.md), or [Operations](../../../resources/protocols/operations-memory.md) detail only for the affected domain.

See [layer-model](../../../resources/protocols/layer-model.md) for the concern-layer overlay on these domains: Product Layer (产品层), Business Layer (业务层), and Engineering Foundation Layer (工程底座层).

## Handoff envelope

Apply [Phase boundaries](../../../resources/protocols/context-coordination.md#phase-boundaries) to determine when a handoff is required. Every required handoff contains:

```text
change/task identity + scope
references and consumed revisions
what: outputs produced
why: decisions and rationale
how: method summary
Rulings made: [Ruling: <what> — <why> — <cost if wrong>; record reference + review due]
unresolved questions and blocking effects
next action
```

### What-Why-How distinction

**What (outputs produced):**
- Artifacts created or updated (with paths/IDs and revisions)
- Status transitions (proposed→accepted, pending→done, etc.)
- Evidence records (criterion → test → result mappings)
- Affected surfaces/modules/contracts
- Verification status (passed/blocked/not-run)

**Why (decisions and rationale):**
- Decisions made during execution with basis
- Trade-offs considered and choices with alternatives rejected
- Assumptions recorded and constraints discovered
- Risk assessments and mitigations selected
- Scope adjustments with justification

**How (method summary):**
- Approach used (TDD, prototype-driven, incremental, etc.)
- Tools/capabilities invoked (optional design slots, external tools)
- Decomposition strategy (if complex)
- Coordination pattern (serial, parallel, delegated)

### Retention by category

| Category | Retained as | Location | Example |
|----------|-------------|----------|---------|
| What | Persistent evidence | change.implementation_evidence, verification.criteria | "AC-3 passed at revision abc123, see evidence.json" |
| Why | Persistent rationale | decisions/, adr/, product.html decision records | "Chose inline feedback over modal to preserve task continuity (ADR-7)" |
| How | Working summary or omitted | .scratch/<run-id>/state.md, not retained post-cleanup | "Used TDD with 3 red-green cycles, see detailed log" |

This aligns with the retention rule: code, tests, and diffs establish **what** and **how** (reconstructible); rationale establishes **why** (not reconstructible).

**Rulings made** list is required; use an empty list when no rulings were made. Carry mechanical and provisional taste rulings from the recovery entry, identifying classification and task/revision, and link consequential rulings retained in Persistent Changes. Include any pending taste review; a ruling is not an accepted decision unless acceptance is recorded. Failed tickets include retry counts, stop reasons, and blocking effects under the [failure policy](../../../resources/protocols/orchestration.md#failure-policy).

References must be accessible to the receiver, including across worktrees. If a reference cannot be shared directly, transport a bounded, revision-labelled excerpt as temporary Working Memory, identifying its canonical source and expiry/revalidation condition. Do not turn the excerpt into a second requirements source. Persist records and minimum evidence needed by the receiver before handing off, including proposed inputs; private conversation is insufficient. Attach the configured run checkpoint only for execution recovery and a view link only for human reading. A view never replaces canonical references. Review feedback follows [Presenter review reconciliation](../../../resources/protocols/presenter.md#review-reconciliation).

## Coordinated writes and claims

The coordinator serializes writes to each shared file/tracker record. Before applying a contribution it rereads the target and consumed premises, matches stable IDs, and reconciles against the current revision. Preserve unrelated edits and conflicting assessments; never use a stale whole-document replacement. Repeated reconciliation with unchanged inputs must create no duplicate records, tickets, or evidence.

Claims are exclusive Working Memory records referencing canonical task identity and base revision. Acquire a claim only after rechecking dependencies and existing claims. Use an available atomic tracker operation or a single serialized writer; a Markdown field edit alone is not a lock. Without safe coordination, execute serially. A handoff transfers the claim explicitly; a context reset or expired session does not silently steal it. Release on verified completion, explicit abandonment, or coordinated transfer. Implementation proposes safe work boundaries; the coordinator schedules them.

## Retention and completion

Before removing Working Memory:

1. Establish the run's state from repository/tracker evidence. A tag, release, or merged commit naming the effort establishes completion, as does the effort's target structure being present at the paths it states; a document's own checklist establishes nothing, because an unchecked box in a shipped effort shows the checklist was abandoned, not the work. Working Memory untouched longer than the configured retention window — default 14 days, measured by the last commit touching it, never by a `Last updated` line — is presumed abandoned and may be removed after explicit user confirmation, whether or not the run completed. For gitignored or untracked Working Memory (e.g. `.scratch/`), where no commit touches the files, retention is measured from the latest file mtime instead. Age authorizes that decision; it does not waive step 4. Active recovery points and drafts inside the window remain available.
2. Retain the canonical ticket/spec, proposals required for review or future work, accepted designs/contracts, version-scoped review decisions with retrievable reviewed content, consequential rationale, a minimal verification summary — criteria, revision, environment, failures and omissions — and release references in Persistent Changes. Abandoned changes retain the reason and unverified scope.
3. Reconcile current behavior, architecture, design rules, and operational state with evidence; preserve history in change records/ADRs. Do not present planned behavior as current.
4. Verify all essential references without the run directory, including reviewed content, necessary visual assets and accepted design rationale. Move unique required evidence before removing raw outputs; references to unavailable logs are insufficient. For each evidence row, record its "referenced by" list — every living tracked document (runbook, ADR, contract, change record) that links to or cites it. If the list is empty, the default disposition is `COMPACT`, not `OK`; the operator may retain the full transcript only by naming the living record that makes it necessary. The reference scan is a lightweight grep of the evidence directory name or task ID across tracked Markdown files.
5. Remove only reconciled execution plans, scratch, claims, temporary excerpts, raw outputs, and session handoffs, and repair routing.

Retention keeps the why and drops the how. Code, tests, configuration and the shipped diff establish how and what; an execution plan's step sequence, task assignment, file manifest and effort estimates are reconstructible from them and are not retained. Rationale is not reconstructible: a completed effort's consequential rationale becomes an ADR under Persistent Changes plus one summary line in the changelog linked to its release reference, after which the plan, checklist and task-breakdown documents are removed. Write one ADR per decision, not one per document — an ADR that compacts a document's contents recreates that document under a new name. Rejected alternatives, deliberate non-goals, and the minimal verification summary survive with the rationale: absent behavior and skipped checks leave no trace in code, so a future reader would otherwise re-propose exactly what was rejected.

Completion compacts Persistent Changes; it does not delete requirements, accepted decisions, or final evidence by default. An archive is optional under repository retention rules. Do not promote an execution transcript wholesale. Preserve user-authored content, update Markdown dates and HTML record dates, and never store secrets or unnecessary personal data in shared context.

## Compatibility aliases

Older records and selectors may use earlier names; treat them as the same concepts, not additional layers: **North Star** means Intent, **Current State** means Current, **Change Context** means Changes, and **Run Context** means Working Memory. Existing selectors and lifecycle labels remain compatible aliases.
