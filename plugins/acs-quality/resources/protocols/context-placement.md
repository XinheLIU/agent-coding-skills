---
protocol: acs:context-placement
version: 1.0.0
status: stable
canonical: https://github.com/XinheLIU/agent-coding-skills/blob/main/system/protocols/context-placement.md
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:27+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Context Placement Protocol

Last updated: 2026-12-05

Where context lives when one person or team works across several projects: inside one project, in a workspace that several projects share, or in a single run. [The shared protocol](skill-declarations.md) decides what kind of record an artifact is; this contract decides which root holds it and which context layer it serves. It adds no memory class and no record format, and a single repository needs none of it.

The model follows the home repository pattern. One repository holds the instructions, skills and documents that several projects share, plus a pointer to each project, and a session whose work spans projects starts there. A monorepo uses the same model with its root as the workspace.

## Two axes

| Axis | Values | Decides |
| --- | --- | --- |
| Placement | `run`, `project`, `workspace` | Which root holds the artifact |
| Context layer | `agent`, `record`, `human`, `derived`, `private` | What role the artifact plays, and so how it is written and maintained |

Neither axis is memory class. A workspace-placed decision is still Persistent Changes, and a Working record is Working wherever it sits. Context layers are also not the product, business and engineering concern layers of [the layer model](layer-model.md). Name the axis you mean: "layer" alone is ambiguous.

## Placements

| Placement | Root | Identified by |
| --- | --- | --- |
| Project | One repository, or one declared boundary inside a monorepo | `docs/agents/memory.md` at the root |
| Workspace | A home repository that points at other repositories, or a monorepo root | `docs/agents/workspace.md` at the root |
| Run | `<work-root>/<run-id>/` under the project or workspace that owns the run | The configured recovery entry |

The workspace root is also a placement with records of its own, so it keeps its own `docs/agents/memory.md` beside the workspace index. Every skill that reads `docs/agents/memory.md` therefore works unchanged wherever a session starts. Root-relative literals in skills and protocols — `docs/agents/memory.md`, `docs/adr/`, `DESIGN.md` — are relative to the resolved project root, not to the session's working directory.

A single repository without a workspace index is the degenerate case: workspace and project coincide, and every rule below reduces to single-repository behavior. Nothing in this contract requires creating a workspace.

## Context layers

| Layer | Holds | Memory class or reason code | Discipline |
| --- | --- | --- | --- |
| `agent` | `AGENTS.md` and its harness alias, routing indexes under `docs/agents/`, path-scoped rules, authored skills | `ROUTING`; `NOT-CONTEXT: tooling` | Instructions and pointers loaded at session start or on demand; never the only home of a normative fact |
| `record` | Specs, tickets, ADRs, `DESIGN.md`, `CONTEXT.md`, product and prototype HTML, changelog, run state | `INTENT`, `CURRENT`, `CHANGES`, `WORKING` | One canonical home per fact; agents and people read the same record |
| `human` | README, guides, install documents, license and notices | `NOT-CONTEXT: interface` | Explains and links records; never the only home of a normative fact |
| `derived` | Reports, dashboards, task graphs, catalogs, packaged bundles, code indexes | `VIEW`; `NOT-CONTEXT: generated` | Rebuilt from declared sources; never edited by hand, never cited as a source |
| `private` | Credentials, `.env` and other secret files, instance configuration, personal data | `NOT-CONTEXT: private` | Never opened, quoted, mirrored or packaged; counted by path rule only |

The layer is read from the class or reason code, so a census records one classification, not two. Product source and vendored corpora are not context and sit outside the layers.

The agent and human layers are two entrances to the same records. The agent layer points into records and the human layer explains them; neither restates them. This is what stops a workspace from growing two diverging copies of each rule, one in instructions for agents and one in guides for people.

When an artifact seems to belong to two layers, `private` wins, then `derived`. Otherwise split it so each part has one layer: an `AGENTS.md` paragraph that states a coding convention moves the convention into a record and keeps a pointer.

## Placement rule

An artifact lives at the narrowest placement that contains every reader expected to rely on it.

1. Relied on by one run only → that run's Working Memory.
2. Relied on by one project → that project.
3. Relied on by two or more projects → the workspace, once. Each project references it instead of copying it.

The unit is the record, not the file. A project document holding one shared rule and ten local ones keeps the ten and gives up the one. Decide from the set of readers, never from the current path: a shared convention that sits in one project because it was first written there is misplaced.

A record moves to the workspace when a second project starts relying on it, and back to a project only when every remaining reader is there. Both moves are confirmed [relocations](#relocation); neither happens automatically.

Configured homes win over the defaults below, as everywhere in the suite. Record a deliberate deviation in the routing index so a census does not report it as misplaced.

## Placement table

| Artifact | Home repository workspace | Monorepo workspace |
| --- | --- | --- |
| Workspace instructions | home `AGENTS.md`, linking the workspace index | root `AGENTS.md`, linking the workspace index |
| Harness alias | `CLAUDE.md` as a symlink or one-line pointer to `AGENTS.md`, at every root that has an `AGENTS.md` | same |
| Workspace index | home `docs/agents/workspace.md` | root `docs/agents/workspace.md` |
| Memory homes of a root | `docs/agents/memory.md` at the home and in each repository | `docs/agents/memory.md` at the root and in each boundary |
| Project instructions | each repository's `AGENTS.md` | boundary `AGENTS.md` when the boundary has rules of its own |
| Coding conventions several projects follow | home `docs/conventions/` | root `docs/conventions/` |
| Conventions one project follows | project `docs/conventions/` or its `AGENTS.md` | boundary, same |
| Domain language | project `CONTEXT.md`; terms two projects share in the home `CONTEXT.md` | boundary `CONTEXT.md`; shared terms in the root `CONTEXT.md`, boundaries listed in the root `CONTEXT-MAP.md` |
| Decision binding two or more projects | home `docs/adr/` | root `docs/adr/` |
| Decision local to one project | project `docs/adr/` | boundary `docs/adr/` |
| Cross-project change | home `docs/changes/<change-id>/`, the parent record | root `docs/changes/<change-id>/` |
| One project's share of that change | project `docs/changes/<change-id>/`, naming the parent | boundary `docs/changes/<change-id>/` |
| Product memory, default `docs/product/<product-slug>/product.html` | the project that ships the product; the home when the product spans projects | the boundary, or the root when the product spans boundaries |
| `DESIGN.md` and `docs/design/prototype.html` | the project that ships the surface | boundary |
| Shared design tokens and component library | one source: the project that ships them, or the home when none does; each consuming project's `DESIGN.md` cites it with a consumed revision | the boundary that ships them, or the root; same citation |
| Working Memory | work root of the placement that owns the run; the home for cross-project runs | root or boundary, by the same rule |
| Derived views | beside the run or record that requested them, naming each source's repository and revision | same |
| Authored skills relied on by two or more projects | home skills directory | root skills directory |
| Authored skills relied on by one project | that project | boundary |
| Installed skills | wherever the installer puts them; not context, never moved or edited | same |
| Private material | ignored paths listed in that root's `## Not context` | same |

HTML follows the same rule as Markdown: one canonical record at the narrowest placement, and anything regenerable is `derived`. A deployed or installed copy of a skill is derived from its source and never edited in place.

## Pointers

Workspace and project point at each other, one line each way, in the home repository pattern's grammar:

```text
<name> (<what it is>): `<path>`. Clone from `<remote>` if missing.
```

`<path>` is absolute, home-relative (`~/`), or relative to the root that holds the pointer — the workspace root for the index and its area files, the project root for a `Workspace` row. Omit the clone clause for a monorepo boundary or a root without a remote. Add a hint when a project needs one, such as `Read its AGENTS.md before changing it.`

- **Workspace → projects.** `## Projects` in `docs/agents/workspace.md` holds one pointer per project. Past about twenty projects, it holds one pointer per area instead, and each area file under `docs/agents/projects/` lists its projects in the same grammar.
- **Project → workspace.** A `Workspace` row in the `## Memory homes` table of the project's `docs/agents/memory.md` holds one pointer to the workspace root. At the workspace root the row names the workspace index instead.

```text
storefront (Next.js web app): `~/repos/acme/storefront`. Clone from `git@github.com:acme/storefront.git` if missing.
payments-api (billing service): `~/repos/acme/payments-api`. Read its AGENTS.md before changing it.
billing (invoices, payments, tax): see `docs/agents/projects/billing.md`.
```

Both kinds of pointer are routing, not records. Each side confirms the other: a workspace is the project's workspace only when its index lists the project and the project's row names the workspace. When the sides disagree, an explicit user reference decides the run, and the disagreement is reported for the next sync.

### Resolution

Resolve the workspace for a project in this order, stopping at the first match:

1. An explicit user reference to a workspace or project.
2. The project's `Workspace` row.
3. The nearest enclosing directory with `docs/agents/workspace.md` whose index lists this project — a monorepo root, or a home repository that keeps project clones inside itself.
4. None: work project-only and say so.

The project for a task is the nearest declared project root enclosing the paths it touches. A session started at a workspace root resolves projects from the request, the change record, or the index, never by scanning every listed project.

## Working across projects

1. **Start where the readers are.** A session whose work spans projects starts at the workspace root, and its Working Memory lives in the workspace's work root, recording which branch or worktree each project uses. Single-project work may start in the project and loads workspace records only when its declarations need them.
2. **Read narrowly.** Load the workspace's `AGENTS.md`, index and `docs/agents/memory.md`, then, for each project the task touches, only its `AGENTS.md`, `docs/agents/memory.md`, top-level listing and git metadata. Load deeper records only as the running skill's declarations require.
3. **Project rules govern inside the project.** Read a project's `AGENTS.md` before changing it. Inside that project its rules win over workspace rules; report a conflict instead of resolving it silently.
4. **Write each fact into its own repository.** Code and records change in the repository that owns them, on that repository's branch or worktree, with its own commits and tracker. Never write into a repository the index does not list. Pushing and opening pull requests stay the user's call.
5. **One clone per project.** Parallel work inside a project uses worktrees of its one clone; a worktree is that project, not another.
6. **Clone only with authority.** A pointer's clone clause is the user's standing approval to clone that remote to that path, and to nothing else. Without one, ask once, naming the remote and the destination. A project that stays unavailable blocks only the work that needs it; report what is blocked and never substitute a record from memory or another project.

## Each project stands alone

A project's build, test, run and release facts stay in the project, so it still works when cloned without the workspace. A project that relies on a workspace record names it with a qualified reference, so a reader without the workspace can see what is missing. The workspace adds coordination and shared records; it never becomes a build dependency of a project.

## References across roots

Inside one repository, use relative links as usual; a monorepo needs nothing more. Across repositories, a relative link breaks on another machine, in a package and in a fresh clone, so name the record instead:

```text
<project>:<repository-relative path>[#anchor] @ <commit>
```

`<project>` resolves through the workspace index, and the commit is the consumed revision. Write the reference as a code literal, never as a Markdown link.

| From | To | Rule |
| --- | --- | --- |
| Project record | Workspace record | Allowed: qualified reference with consumed revision |
| Workspace record | Project record | Allowed: a parent change names its project records; the index names projects |
| Project record | Another project's record | Allowed, qualified; when both projects rely on the fact, relocate it to the workspace |
| Any record | Any run's Working Memory | Prohibited, as within one repository |
| Any record | A derived view | Informational only, as within one repository |

A project never maintains a copy of another root's record; it holds a qualified reference. Where a tool needs the content inline — shared design tokens in a `DESIGN.md` frontmatter are the common case — a pinned copy naming its source and revision is a derived view: refreshed from the source, never edited. A run that cannot reach a source may carry a bounded, revision-labelled excerpt as temporary Working Memory under [the handoff rule](skill-declarations.md#handoff-envelope).

In skills and protocols, workspace and cross-repository paths are code literals. The suite resolves them at run time from the indexes above and never packages them.

## Cross-project changes

A change that spans projects keeps one change ID everywhere.

- The **parent** lives in the workspace: the canonical spec and acceptance criteria, decisions binding more than one project, and the order in which project work lands. Its status is the change's status.
- Each project holds a **child** at `docs/changes/<change-id>/` that names the parent by qualified reference. It holds that project's tickets, evidence and local decisions, and its status is that project's status only.
- Ordering between projects lives on the parent and is scheduled by the coordinator running at the workspace. A child never lists another project's child in `depends_on`: no coordinator started inside one project can see both.
- The parent completes only when every child has completed or been dropped with a recorded reason. A child completing never completes the parent, as [one change, multiple contributions](skill-declarations.md#one-change-multiple-contributions) already requires.

Trackers stay where they are: each child's tickets go to its project's tracker, and the parent goes to the workspace tracker when one is configured, otherwise to its local record.

## Relocation

Moving a record between placements is the census disposition `RELOCATE`, confirmed as its own group. It differs from `MOVE`, which reconciles a fact into its domain record inside one root.

1. Confirm the destination and the reader set that justifies it.
2. Write the record at the destination with a provenance line, `Relocated from <project>:<path> @ <commit>`. Git history does not follow a file across repositories; that line is the only bridge.
3. Update inbound references in every scanned root.
4. Leave a one-line pointer at the old path. A later census deletes it once nothing cites it.

A duplicate — one fact held in two roots — keeps one copy. Diff the copies, keep the newest content, relocate it when its placement is wrong, and `DELETE` the others once their inbound references point at the survivor.

Inside a monorepo, relocation is a `git mv` plus the same reference updates, and history follows the move.

## Monorepo boundaries

A monorepo becomes a workspace when the user declares its boundaries; until then it is one project.

1. **Suggest.** Propose candidates from evidence already in the repository: the contexts in `CONTEXT-MAP.md`, nested `AGENTS.md` files, and workspace manifests such as `pnpm-workspace.yaml`, `package.json` workspaces, `Cargo.toml` `[workspace]`, `go.work`, or a uv workspace in `pyproject.toml`.
2. **Review.** The user accepts, merges or drops candidates. A package is not automatically a project; a boundary earns its place when it has readers of its own — its own team, release or decisions.
3. **Record.** The reviewed list in `## Projects` of the root's `docs/agents/workspace.md` is authoritative, and detection never overrides it. Each boundary gets a `docs/agents/memory.md` whose `Workspace` row names the root.

Everything else in this contract applies unchanged, except that relative links work across boundaries and history follows a move.

## Privacy and visibility

- Never open `.env` and other secret files. List them under `## Not context` with reason `private`, and count them by rule.
- A `private` artifact is never mirrored into a workspace, quoted into a record or packaged.
- Content flows only toward equal or narrower visibility. Never copy a private repository's record, path or remote into a public repository. A public project may omit its `Workspace` row; resolution then falls through to the next step.
- A workspace shared with a team holds no personal data. A personal workspace keeps personal material under an ignored path declared in its `## Not context`.

## Census across roots

A census that covers a workspace scans each root separately — the workspace root, each listed project in scope, and each work root — and states, for every one, that classified plus excluded equals the scan count. Each row records its placement; a misplaced row records `current → target`.

Citation counts for a workspace record sum across every scanned project. When a listed project was not scanned, the count is `incomplete` and the row keeps its disposition instead of defaulting to `COMPACT`: a shared record cited only from projects outside the scan is not unused.

Pointer drift is an `UPDATE` on the routing row: a `Workspace` row naming another workspace, a path with no workspace index, or a workspace that does not list the project; a listed path that does not exist and has no clone clause; or a remote that differs from the clone's `origin`. A listed project without a `Workspace` row is a one-way link: report it for confirmation, since a public project may omit the row on purpose. A missing project with a clone clause is unavailable, not drifted.

The source checkout's coordination kernel checks this mechanically: `python3 scripts/acs-coordination.py placement <path>` resolves the workspace and project for a path, lists every pointer's link state, and exits nonzero on drift. It reads routing files and git remotes only; it never clones.
