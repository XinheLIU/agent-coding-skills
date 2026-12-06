# Context placement across repositories and monorepo boundaries

Last updated: 2026-12-05

Change: context placement and home repository support
Status: accepted
Basis: user-approved plan, 2026-12-05, on top of `6148844`; replace with the shipping commit or tag at release
affects: `system/protocols/context-placement.md`, `system/protocols/skill-declarations.md`, `system/protocols/context-coordination.md`, the four domain memory contracts, `system/protocols/layer-model.md`, `system/skills-src/context/**`, `system/skills-src/design/ux/acs-design-context/SKILL.md`, `scripts/acs-coordination.py`, `system/evals/validate_suite.py`

## Context

The suite was repository-scoped by construction. `docs/agents/memory.md` was the only routing index, the census boundary was `git ls-files` inside one repository, and no record class could say "this belongs to several projects". A user working across repositories either copied shared conventions, skills and decisions into every repository, where the copies drifted, or worked without the overview. Matt Pocock's [home repository pattern](https://www.aihero.dev/the-home-repo-pattern) answers this for one person's setup: one repository holds shared skills, instructions and documents plus a pointer to every other repository, and sessions that span repositories start there. The suite needed the same answer as a context-management rule its skills apply for any user, including inside a monorepo, without turning this repository into a home repository.

"Layer" already carried several meanings, so a request for "agent layers and human layers" could not be met by adding a sixth unexplained one.

## Decision

A new contract, [`context-placement.md`](../../system/protocols/context-placement.md) (`protocol:acs:context-placement` v1.0.0), adds two axes beside memory class:

- **Placement** — `run`, `project` or `workspace` — decides which root holds a record: the narrowest one containing every reader expected to rely on it. The unit is the record, not the file. Moving between placements is the new census disposition `RELOCATE`, always confirmed, with a provenance line because git history does not follow a file across repositories.
- **Context layer** — `agent`, `record`, `human`, `derived`, `private` — is read from the existing class or reason code, so a census still records one classification. The agent and human layers are two entrances to the same records; both point, neither restates. Two reason codes are new: `tooling` for authored skills and rules, and `private` for material that is counted by path rule and never opened.

A workspace root keeps `docs/agents/workspace.md` beside its own `docs/agents/memory.md`, so every skill that reads `docs/agents/memory.md` works unchanged at either kind of root. Workspace and project point at each other in the home repository pattern's one-line grammar; a project's `Workspace` row and the workspace's `## Projects` list confirm each other. A cross-project change keeps one ID: the parent in the workspace owns status and ordering, each project holds a child, and children never depend on each other directly. A monorepo becomes a workspace only when the user reviews and records its boundaries; detection only suggests them.

`acs-init-context` gains a workspace mode and `acs-sync-context` a Workspace census, accounted per root. The coordination kernel gains a read-only `placement` command that resolves pointers and exits nonzero on drift, which makes the two-way rule testable.

The consistency pass that accompanied the change makes every skill open the same way — frontmatter, H1, `Last updated`, `## Context contract` — and the validator now enforces that order and requires skills that write routing to link the placement contract.

## Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|---|---|---|---|
| A workspace memory class beside Intent, Current, Changes | One familiar concept | A shared decision is still a decision; a second class duplicates every domain contract by location | Class follows role, not location — the rule the suite already relies on |
| Pointers in one direction only | Half the routing to maintain | A session started in a project cannot find its workspace, and drift is invisible | Each side confirming the other is what makes drift detectable |
| A separate workspace setup skill | Focused trigger | Duplicates setup, spends description budget, and needs a new handoff consumer | Workspace mode reuses init-context's steps per root |
| Copy shared records into each project | Each project complete on its own | Copies diverge silently | A qualified reference with consumed revision shows what is missing; only a tool-required inline copy is allowed, pinned and derived |
| Treat package manifests as the monorepo boundary list | No user step | A package is not a project; boundaries need their own readers | The reviewed list is authoritative; manifests and `CONTEXT-MAP.md` only suggest |
| Reuse `MOVE`/`PROMOTE` for moves between roots | No new disposition | Both mean reconciling a fact from scratch into its domain record inside one root | `RELOCATE` carries the cross-repository provenance and reference updates those lack |
| Name the attribute "scope" | Matches the first plan | "Scope" already means authorized work and the `OUT-OF-SCOPE` disposition | "Placement" has no other meaning in the suite |
| Rename `When NOT to use` and `Completion criteria and hard rules` during the heading pass | One naming style | Both are enforced by trigger reciprocity and the compaction-core contract | Kept as the canonical names; synonyms were folded into them and `## Boundaries` |

## Consequences

- A single repository needs no new file. Every rule degenerates to the previous behavior when no workspace index exists.
- Root-relative literals in skills and protocols now mean "relative to the resolved project root".
- A citation count that misses a listed project is `incomplete` and never defaults a shared record to `COMPACT`; the census would otherwise compact records cited only from unscanned projects.
- Cloning is a security-sensitive stop unless a pointer's clone clause covers that remote and destination. Writing into a repository the index does not list is outside every run's authorization.
- Public and private visibility is the user's classification; the kernel does not query hosting providers. A public project may omit its `Workspace` row, which the kernel reports as a one-way link rather than drift.
- Workspace paths stay code literals, never Markdown links, so packaging never depends on a workspace.

## Expiry Condition

This decision should be revisited when:
- A supported harness loads several repository roots natively in one session, making the workspace index redundant
- Workspaces routinely exceed the area-file scale the pointer grammar was sized for
- Teams need git submodules or another linking mechanism the pointer grammar cannot express

If none triggered by 2027-12-01, review anyway.
