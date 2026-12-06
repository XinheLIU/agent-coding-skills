---
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:29+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Document Census

Last updated: 2026-12-05

Procedure for the census, effort verdicts, and why-extraction steps of [`acs-sync-context`](../SKILL.md). Classification vocabulary and the two axes live in [the layout guide](../../acs-init-context/references/canonical-doc-layout.md); retention law lives in [the protocol](../../../resources/protocols/skill-declarations.md).

## Boundary

**Routing lines are not retention authority.** If a memory routing index (`memory.md`) names a directory as the home for a category of content (e.g. "historical architectural rationale"), that routing does not exempt the directory from classification. During census, verify that the named directory contains at minimum one document that records a *decision* (why A not B), not merely a state description. If no such document exists, the routing line is stale; apply normal disposition criteria to every file in the directory.

```bash
git ls-files '*.md' '*.html'
```

The work root is ignored, so nothing in it appears in that list. Enumerate it with a second named scan of the configured work root, one `WORKING` row per run directory: the execution plans, raw outputs, claims, and handoffs that completion retention removes live there, and no history holds them once gone. Report any other untracked candidates from a third named scan. Do not walk the filesystem for the boundary: a bare `find` descends into vendored corpora that repository instructions forbid touching, inflating the count with files no disposition applies to.

Read the configured `## Not context` rules from memory configuration before deriving any. They are a reviewed repository fact; re-deriving them each run invites disagreement between runs.

Narrow the boundary to changed paths in Fast mode. Fast mode then reports a scoped finding list and claims no completeness.

### Workspace boundary

In Workspace mode, run the same scans in each root — the workspace root, each listed project in scope, and each work root — with `git -C <root> ls-files '*.md' '*.html'`. A monorepo is one repository: scan it once and assign each path to the nearest declared boundary, or to the root. Each root's own `## Not context` rules apply inside that root only.

A listed project that is not on disk is not scanned. Name it in the scope line, and mark every count that depends on it `incomplete`. Do not clone to complete a census; [cloning needs its own authority](../../../resources/protocols/context-placement.md#working-across-projects).

## Accounting

Each document lands in exactly one classification row, or inside one named exclusion rule carrying its file count. Classified rows plus excluded counts equal the scan count, stated for each scan and, in Workspace mode, for each root. State that arithmetic; it is what makes the census reviewable, and "etc." breaks it.

Exclusion rules name a path pattern, its reason code, and its count:

| Rule | Reason | Files |
| --- | --- | --- |

Classified rows carry evidence and destination:

| Path | Class | Disposition | Citations | Basis | Why destination | Owner |
| --- | --- | --- | --- | --- | --- | --- |

`Basis` carries evidence and age together — a revision or tag plus the commit-measured age, for example `v0.4.0 / 17c3eb2 · untouched 4d`. `Why destination` is `—` for every row except `PROMOTE`, `RELOCATE` and `EXPIRE`; a `RELOCATE` row names the projects that rely on the record.

Workspace mode adds a `Placement` column after `Class` — `run`, `project` or `workspace`, or `current → target` for a `RELOCATE` row — and writes each path root-qualified as `<project>:<path>`. `Citations` records the count of living tracked documents (runbooks, ADRs, contracts, change records) that link to or cite this row; see the citation scan below.

### Citation scan

After populating the classification rows, run a lightweight grep for each row's document filename stem or task ID across tracked Markdown files:

```bash
git ls-files '*.md' | xargs grep -l "<filename_stem>" 2>/dev/null
```

In Workspace mode, run the scan in every scanned root for each workspace-placed row and each `RELOCATE` candidate, using `git -C <root> ls-files '*.md'`, and sum the counts. A count missing any listed project is `incomplete`.

Record the matching file count in `Citations`. A document with zero inbound citations from living tracked files receives a default disposition of `COMPACT`, not `OK`. An `incomplete` count never triggers that default: a shared record cited only from unscanned projects is not unused. The operator may retain the full transcript only by naming the living record that makes it necessary. This check implements the "referenced by" rule in the [protocol's retention step 4](../../../resources/protocols/skill-declarations.md#retention-and-completion); it runs at census time so the discriminating signal is visible during confirmation, not only at the retention gate. Rows whose disposition was already `DELETE`, `EXPIRE`, `MOVE`, `PROMOTE`, `RELOCATE`, or `STRUCTURAL` keep that disposition — the citation count informs confirmation, not override.

## Effort state

Decide each `WORKING` row from repository evidence. First match wins:

| Evidence | Verdict |
| --- | --- |
| A tag, release, or merged commit whose message or scope names the effort | `COMPLETE` |
| The effort's target structure exists at the paths it states | `COMPLETE` |
| Target structure partial, named absent items still absent, the document or its ticket touched inside the window | `PARTIAL` |
| Target structure partial, an open ticket, branch, or recent commit references the effort | `ONGOING` |
| No target structure, nothing referencing it, untouched past the window | `ABANDONED` |

A document's own checklist is not evidence of its state. Unchecked boxes in a shipped effort show the checklist was abandoned, not the work. Measure age with `git log -1 --format=%ad -- <path>` — `git -C <root>` in Workspace mode — never a `Last updated` line.

`PARTIAL` and `ONGOING` rows keep their documents. Name what remains and route it to its owner instead of expiring the record that tracks it.

After assigning an effort-state verdict, inspect every Persistent Changes row associated with `COMPLETE` or `PARTIAL` efforts. Rows whose content is transcript-class receive disposition `COMPACT`. A row is transcript-class if it contains per-task implementation logs, raw test run outputs, screenshots, step-by-step procedure traces, or intermediate drafts — files that record *how* work was done rather than *what criterion was met*, *at which revision*, *what failed*, or *why*. Rows that hold acceptance criteria, revision hashes, environment specifications, failure records, or release pointers are retained as `OK`.

## Extract the why

For each `PROMOTE`, `EXPIRE`, or `COMPACT` row:

1. **Separate.** Split the document into rationale — why this shape, what was rejected, what constraint forced it, what was deliberately left out — and procedure: steps, task assignments, file manifests, checkboxes, estimates. Procedure is what the shipped diff already encodes.
2. **Test each rationale item** against the three conditions in [the ADR bar](../../acs-init-context/references/ADR-FORMAT.md#when-to-offer-an-adr). Items that pass become one ADR per decision at the configured decision-record home, `Status: accepted`, `Basis:` naming the tag or commit that shipped it. Items that are durable but fail the bar go to the relevant Persistent Current document or change record.
3. **Write one changelog line** under the shipping version heading, or under the unreleased heading when no tag exists yet, to be backfilled at release. It says what changed, why in a subordinate clause, and links the ADR and the release reference. The tag carries the how and the what.
4. **Verify with the source unavailable.** A reader with only the ADRs and the changelog line must be able to answer why the repository is shaped this way, and every link must resolve. Incomplete extraction leaves the row unexpired or uncompacted. A `COMPACT` row may not proceed unless either (a) no decision rationale is present in the content being compacted, or (b) any present rationale has been recorded in an ADR through steps 1–3 above.

One ADR per decision, not one per document. A long plan may yield two ADRs and one changelog line, or zero ADRs and one changelog line when nothing meets the bar. An ADR that compacts a document's contents recreates that document under a new name.

This skill may write an ADR whose content is historical: accepted, with its basis being the revision that shipped it, and no open question. An ADR that decides anything still open belongs to the design owner; route it there and keep the source document until the decision lands.

## Present and confirm

Persist the census to the configured recovery entry's run directory as `context-census.md` before presenting. The confirmation is a review decision, and [the Presenter contract](../../../resources/protocols/presenter.md) requires reviewed content stay retrievable.

Present one message in this order:

1. **Scope** — one line: mode, baseline, and counts, including how many were classified and how many excluded by how many rules. Workspace mode gives one line per root and names any listed project not scanned.
2. **Exclusions** — the rule table, a line per rule. It answers "did you look at everything" before the reader wonders.
3. **Classified rows grouped by disposition**, least destructive first. Each census row records file count and total size (format: `N files / X KB`). Collapse `OK` to a count **unless** the directory exceeds 200 KB total or contains more than 10 files of the same structural type (e.g. `IMPL-*.md`, `VERIFICATION-batch*.md`, screenshots) — directories that trip either threshold must appear as individual rows with an explicit disposition, not as an OK fold. Expand `DELETE` and `EXPIRE` last and in full, every path spelled out with its basis and why destination, and every untracked path marked unrecoverable. The same structural-type collapse applies to `COMPACT`, `MOVE`, `PROMOTE`, `RELOCATE`, and `STRUCTURAL`: files that share a structural type (matching `IMPL-*.md`, `VERIFICATION-*.md`, screenshots under one task directory, etc.) or share a parent directory and disposition may be presented as one named collection — `verification transcripts, 49 files / 275 KB` — with file count, total size, one representative path, and the common disposition. The collection is one confirmation question, not forty-nine. Expand a collection to individual rows on user request or when the collection is ambiguous (mixed dispositions, mixed citation counts, or mixed effort verdicts).
4. **The close** — state what is established from tag, commit, or shipped-structure evidence; what rests on age alone, named as an assumption with its consequence; and where repository evidence and a document's own claims disagree, with the observation that settles it.
5. **One question per disposition group** — confirm, amend named rows, or decline. Not one question per file: a retention sweep is a batch decision, and twenty sequential prompts is the same defect in another costume. Declining ends the run with the census as the deliverable.

The table is a view. The classification is the domain result; layout carries no conclusion the census record lacks. Markdown in conversation suffices for Fast mode or read-only requests. **Full mode always generates an HTML companion** using [the sync template](context-sync-template.html) at `<work-root>/<effort>/context-sync-YYYY-MM-DD.html`, following [the visual report contract](../../../resources/skills-src/authoring/references/visual-report.md). Include `<meta name="generated">` and `<meta name="source-revision">` tags. This is a dated report showing the confirmed plan and applied actions.

Record the retention outcome as a Persistent Changes entry — usually the same changelog line from step 3 above — naming what was removed and on what basis. Without it a run removes durable records and then removes the only account of why.
