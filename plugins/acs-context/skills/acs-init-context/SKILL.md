---
name: acs-init-context
description: Use when context setup is requested for a repository or a multi-repository workspace, or missing routing blocks a required persistent write.
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:29+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Init Context

Last updated: 2026-12-05

## Context contract

```yaml
context:
  requires: []
  retrieves: [repository.instructions, context.existing_records]
  produces: [context.routing]
  updates: [context.configuration, run.state]
  invalidates: [context.broken_references]
  handoff_to: [coordinator]
```

Shared semantics: [shared protocol](../../resources/protocols/skill-declarations.md#skill-declarations); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Domain results and proposed transitions use those contracts; existing authorization persists.


Set up routing for Working and Persistent Memory under the model in [the protocol](../../resources/protocols/skill-declarations.md), placing each record at the root [context placement](../../resources/protocols/context-placement.md) assigns it. Do not define another layer scheme.

`AGENTS.md` and `docs/agents/memory.md` are routing indexes. They point at canonical sources instead of copying their contents.

## Choose the mode

- **Project mode** (default): steps 1–7 below, for one project root — a repository, or one declared monorepo boundary. Resolve its workspace first under [placement resolution](../../resources/protocols/context-placement.md#resolution); a project that belongs to one records the `Workspace` row and leaves shared records to the workspace.
- **Workspace mode:** the user asks to work across several repositories through a home repository, to set one up or repair it, or to declare monorepo boundaries. Load [`references/workspace-setup.md`](references/workspace-setup.md); it runs these same steps once per root it creates or repairs, behind one confirmation gate.

## 1. Inspect

Read the repository's current agent instructions, memory config, manifests, CI config, work root, durable context documents, and code-index signals. Derive commands and paths from the environment.

Inspection is complete when each prospective output is classified as `keep`, `create`, or `repair`, and every proposed value has either repository evidence or a named user decision.

If routing and all configured outputs are healthy, report that setup is already complete and stop. Use `acs-sync-context` for content drift.

## 2. Resolve configuration

Reuse settled choices. Resolve only these missing values:

- **Work root:** preserve an established location; otherwise `.scratch/`.
- **Recovery entry:** exactly one per run, default `<work-root>/<run-id>/state.md`. Preserve an explicitly configured JSON entry. Link optional scheduler `execution.json` from the entry; it cannot own another next action or canonical ticket status.
- **Issue tracker:** preserve the repository's tracker; otherwise GitHub when the remote proves it, local Markdown when it does not.
- **Change records:** preserve the canonical ticket/spec home; new local changes use tracked `docs/changes/<change-id>/`. Keep canonical ticket ID distinct from branch/run identity.
- **Operations:** link relevant environment/build/deploy constraints and existing release-evidence homes; load the Operations contract only when needed.
- **Active effort:** explicit user selection, current branch mapping, or a documented repository rule.
- **Workspace:** a pointer to the workspace root when the project belongs to one, in [the pointer grammar](../../resources/protocols/context-placement.md#pointers); none for a standalone repository. A public project whose workspace is private may omit it.
- **Product memory:** preserve the existing canonical product path and identity; new products use `docs/product/<product-slug>/product.html`. Map increments to that same product. Read [the product contract](../../resources/protocols/product-memory.md) when product work exists; do not migrate legacy docs as an incidental setup action.
- **Design memory:** the durable design triad is root `DESIGN.md` (how) and `docs/design/prototype.html` (what), linked to `product.html` (why). Read [the design contract](../../resources/protocols/design-memory.md) when design work exists; a legacy `docs/design/system.md` stays canonical until `acs-design-context` migrates it — not an incidental setup action.
- **Domain memory:** one root `CONTEXT.md` by default; use a context map only when distinct bounded contexts already exist.
- **Not context:** path rules for product source, generated build output, vendored corpora, repository interface files, authored agent tooling, and private material, each with its reason code. List secret files by path rule without opening them. Derive them from the build scripts, ignore rules, and repository instructions. Recording them once makes the audit boundary a reviewed repository fact instead of a per-run judgment.
- **Retention window:** how long Working Memory may sit untouched before it is presumed abandoned; default 14 days, measured by the last commit touching it.
- **Decision records:** preserve an existing home; otherwise `docs/adr/`, created lazily when an ADR is warranted.
- **Changelog:** the existing changelog, which is the promotion target for retained summary lines.
- **Code index:** disabled by default; offer it only when repository scale makes repeated source search materially expensive.

Configuration is complete when a cold session can resolve both memory classes and enabled domain homes without guessing.

## 3. Confirm the configuration

Present the resolved configuration in one message: a table with every value from step 2 — work root, recovery entry, tracker, change records, active effort, workspace, domain homes, not-context rules with reason codes, retention window, decision records, changelog, code index — each tagged `keep`, `create`, or `repair` with the repository evidence or user decision that resolved it. Below it, list exact files to create or update, existing content to preserve, verification commands, and any dependency installation.

Ask one confirmation question for the whole plan, not one per value; amendments come back as named rows. This gate exists because later syncs treat these values as reviewed repository facts: the not-context rules decide what a census excludes, and the retention window is what authorizes an `EXPIRE`. Existing explicit authorization for a named value persists and is not re-requested. A skipped or declined item stays unchanged. A non-interactive run stops here, records the unconfirmed configuration as an open question, and writes nothing.

The plan may include:

- `docs/agents/memory.md`
- the work-root ignore rule
- the configured recovery entry for an active run (default `<work-root>/<run-id>/state.md`)
- a short startup sequence and memory pointer in `AGENTS.md` or `CLAUDE.md`
- an optional environment check script when the repository lacks one and cold starts are otherwise ambiguous
- an optional code index and its routing pointer

Create `CONTEXT.md`, ADRs, and product documents only when the repository already has facts that belong there. Empty placeholders add no routing value.

After confirmation, generate an HTML companion view using [the setup template](references/context-setup-template.html) at `<work-root>/<effort>/context-setup-YYYY-MM-DD.html`. The view consolidates the configuration table, files to create, and verification commands into one reviewable page following [the visual report contract](../../resources/skills-src/authoring/references/visual-report.md). Include `<meta name="generated">` and `<meta name="source-revision">` tags. This is a dated report, not a living view.

## 4. Write routing and working memory

Load [`references/working-memory.md`](references/working-memory.md) for the active-effort shape. Write `docs/agents/memory.md` with the resolved work root, single recovery-entry path, tracker, active-effort rule, workspace pointer, domain-memory layout, product-doc path, not-context rules, retention window, decision-record home, changelog, and code-index status.

Use [`references/templates/AGENTS.template.md`](references/templates/AGENTS.template.md) only for missing routing sections. Preserve user-authored instructions. Every context pointer must name the condition that makes an agent open its target, and every target must resolve.

Create the configured recovery entry only for a real active run. It must identify the current status, one concrete next action, blockers, canonical change/task and status references, consumed revisions, and the minimum pointers needed to resume. Confirm the work root is ignored.

This step is complete when the memory config resolves both memory classes and enabled domain homes and the active effort can resume from that entry without reconstructing prior conversation.

## 5. Route durable facts

Load [`references/canonical-doc-layout.md`](references/canonical-doc-layout.md). Move or link existing durable facts to one canonical lifecycle-appropriate home:

- terminology and bounded-context language -> `CONTEXT.md` or `CONTEXT-MAP.md`
- settled, durable trade-offs -> `docs/adr/NNNN-<slug>.md`, paired with one summary line in the configured changelog linked to the release reference; the ADR carries the rationale, the changelog carries the visibility
- product intent -> the configured durable product document (new default `docs/product/<product-slug>/product.html`)
- a fact two or more projects rely on -> its workspace home; in project mode, report it as a `RELOCATE` candidate instead of writing outside this project

Use [`references/CONTEXT-FORMAT.md`](references/CONTEXT-FORMAT.md) and [`references/ADR-FORMAT.md`](references/ADR-FORMAT.md) only when that branch is earned. Preserve unique rationale and leave pointers where a fact moved.

Route only the facts encountered while establishing homes. A full sweep of an existing document tree is `acs-sync-context` Full mode, run after this setup so the census has confirmed not-context rules and a retention window to work from.

This step is complete when each routed fact has one canonical home and routing files contain pointers rather than copies.

## 6. Build the optional code index

Skip this step when `Code index: disabled` is recorded. Otherwise load [`references/index-tools/external-tools.md`](references/index-tools/external-tools.md), recommend a tool from repository needs, and obtain approval before adding its dependency.

Build the index, query one known symbol, and confirm the result against source. Record its tool, path, query command, and refresh command in the routing indexes. Runtime-specific MCP wiring requires an explicit request.

This step is complete when the recorded query works from a cold shell and returns a source-verified result.

## 7. Verify cold start

Follow only the new startup sequence: run the recorded environment check when present, inspect recent history, resolve the active effort, read the configured recovery entry, and follow its pointers. Verify every new local link and literal command.

Setup is complete when that sequence reaches one executable next action, all configured memory paths resolve, and no repository fact was duplicated into a second canonical home. Report created, repaired, skipped, and deferred items. Leave commits to the user.

## Guardrails

- Use code, manifests, and configuration as executable evidence; maintain useful Persistent Current summaries with evidence and revisions, and keep historical rationale in Persistent Changes/ADRs.
- Preserve user-authored sections and unrelated state.
- Move unique rationale to its canonical home before removing a stale copy.
- Store credentials, personal data, and large raw logs outside shared memory. Never open `.env` or other secret files; a `private` rule counts them unread.
- Write only inside the root being set up; a workspace-mode run writes only to the roots its confirmed plan names.
- Add hooks, watchers, daemons, dependencies, and runtime configuration only with explicit approval.
