---
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:29+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Workspace Setup

Last updated: 2026-12-05

Workspace-mode procedure for [`acs-init-context`](../SKILL.md). [Context placement](../../../resources/protocols/context-placement.md) owns placements, context layers, the pointer grammar and the placement table; this file only sequences setup. The flow adapts Matt Pocock's [home repository pattern](https://www.aihero.dev/the-home-repo-pattern): inventory, bucket, agree, apply.

A home repository workspace spans several git repositories. A monorepo workspace is one repository whose root coordinates declared boundaries. Both get the same layout; only discovery and branching differ.

## Rules for the whole run

- Look up every fact yourself — filesystem, git, the hosting CLI — and bring the user only decisions.
- Read only until the plan is confirmed in step 3.
- Never open `.env` or other secret files. Record them as `private` path rules, unread.
- Put decisions to the user in rounds under [Questioning](../../../resources/protocols/questioning.md): number each question, give the recommended answer, word it so "yes" accepts it, and hold a question that depends on an open one for a later round.
- Never edit an installed skill or a user-level skill folder; they are read for the inventory only.
- Commits, pushes and new remotes stay the user's call.

## 1. Inventory the roots

**Home repository.** Find the git repositories under the directory the user names, defaulting to the parent of the current repository. Skip dependency, build and vendored folders, and stop descending once a repository is found. For each repository record its path, remote, visibility, last commit date, and whether it already has `AGENTS.md`, `CLAUDE.md` or `docs/agents/memory.md`.

Ask in the first round:

1. Which repositories the workspace points at — recommend those with recent commits.
2. Where the home repository lives and whether it is new or existing — recommend a new private repository beside the others.
3. Whether it is personal or shared with a team — a team workspace holds no personal material.
4. Which file the harness loads at session start: `AGENTS.md`, `CLAUDE.md` or both — recommend what the setup already shows; the other becomes an alias.

**Monorepo.** Suggest boundaries from the evidence named in [monorepo boundaries](../../../resources/protocols/context-placement.md#monorepo-boundaries) and ask the user to accept, merge or drop each. The root is the workspace; nothing is written outside the repository.

Done when every repository found or boundary suggested is marked in or out, and every first-round question is answered.

## 2. Inventory the shared material

Across the chosen roots and the user's skill folders, list every authored skill (a folder with `SKILL.md`), every `AGENTS.md`, `CLAUDE.md` and routing index, and every document written for agents or shared across projects: coding conventions, glossaries and `CONTEXT.md` terms, ADRs, design tokens.

Sort each item into exactly one bucket:

| Bucket | Test | Destination and disposition |
| --- | --- | --- |
| shared | True of two or more chosen projects | Workspace, one copy — `RELOCATE` |
| duplicate | The same item in several places | Diff the copies; the newest goes to its placement — `RELOCATE`; the rest `DELETE` once references point at it |
| project-specific | About one project's code, commands, domain or decisions | Stays — `OK` |
| installed | From a published skill set, marketplace or package | Stays installed — `OUT-OF-SCOPE` |
| private | Secret, personal or instance-specific | Stays, unread — `OUT-OF-SCOPE` with reason `private` |

Split a mixed document by record. An `AGENTS.md` holding a shared coding convention and a project's build commands gives the convention to the workspace's `docs/conventions/` and keeps the commands.

Done when every item sits in exactly one bucket and, for each root, items found equal items bucketed.

## 3. Agree the plan

Present one message:

1. Every item with its current path, bucket, destination and disposition. Group items that share a bucket and parent directory into one named collection, as the census does.
2. The workspace `AGENTS.md`: a short introduction, the session-start rule — read `docs/agents/workspace.md`, then only the projects the task touches — and the rules that bind every project. Conventions themselves go to records, not here.
3. `docs/agents/workspace.md`: one pointer per project in [the pointer grammar](../../../resources/protocols/context-placement.md#pointers), a hint where a project needs one, and area files under `docs/agents/projects/` past about twenty projects.
4. The workspace's own `docs/agents/memory.md`, resolved by project-mode step 2 for the workspace root, and each project's `Workspace` row.
5. Files to create or change in each root, content preserved, the branch to create in each repository, and the verification commands.

Ask one confirmation question for the whole plan; amendments come back as named rows, and further rounds settle open items. A non-interactive run stops here, records the unconfirmed plan as an open question, and writes nothing.

## 4. Apply the plan

1. Create or repair the workspace root: `AGENTS.md`, its harness alias — a symlink where the platform supports one, otherwise a one-line pointer — `docs/agents/workspace.md`, and its `docs/agents/memory.md` through project-mode step 4.
2. Copy each shared item, and the surviving copy of each duplicate, into its workspace home. Records carry the relocation provenance line; skill folders are copied whole, and their provenance goes in the setup report.
3. In each project, on a new local branch, write the `Workspace` row, replace each moved record with a one-line pointer, and remove moved skill copies. Project-specific material stays. A monorepo uses one branch for the whole change.
4. Verify from a cold session at the workspace root: follow `AGENTS.md` to the index, open one listed project, resolve its `Workspace` row back to the workspace, and resolve one shared record from inside that project.

Skills kept in the workspace load when a session starts at the workspace root. To use them from a session started inside a project, deploy them through the harness's or installer's user-level mechanism; a deployed copy is derived and never edited.

Report each row's outcome, the branch created in each repository, every skipped item with its reason, and anything left unverified. Generate the setup companion view with the project-mode template, one section per root.

Done when every confirmed row is applied or reported as skipped, and the two-way pointer check passes for every listed project.

## Later changes

- **A project joins or leaves.** Add or remove its pointer and its `Workspace` row; run project mode for a joining project that has no routing.
- **A record gains or loses a relying project.** `acs-sync-context` in Workspace mode reports the `RELOCATE`; this skill moves records only during setup.
- **The list passes about twenty projects.** Move pointers into area files and keep one pointer per area in the index.
