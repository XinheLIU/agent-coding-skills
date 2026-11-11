# Organize skills by lifecycle phase, not by domain

Last updated: 2026-11-11

Change: IMPROVEMENT-PLAN — AI-Native SDLC alignment
Status: accepted
Basis: shipped across `17c3eb2`..`eb84af4`, tagged `v0.4.0`; target tree present at `system/skills-src/{plan,design,build,test,deploy,maintain}`
affects: every skill path, `catalog/skill-set.json`, plugin boundaries, workflow names

The suite was organized by domain — `product/`, `design/`, `engineering/`, `quality/`, `operations/`, `craft/` — which named the team that owns a skill rather than the moment a user needs it. Users arriving at 47 skills had to know that "write a PRD" lives under `product/` and "review this code" under `quality/`, and there were no top-level entry points: navigating 47 skills instead of invoking a handful of verbs. Skills were re-grouped under the six lifecycle phases of Anthropic's AI-native SDLC playbook, so the directory a skill lives in is the phase a user is in when they want it.

## Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|---|---|---|---|
| Keep domain organization, add routing layer | Preserves existing paths, no breaking change | Creates mismatch between organization and usage, adds maintenance burden | Double organization without solving discoverability |
| Flat structure (no subdirectories) | Simplest possible layout | 47 files in one directory, no grouping benefit | Eliminates navigation structure entirely |

## Consequences

`deploy/` currently exists as an empty phase directory. The lifecycle vocabulary commits the suite to a deploy phase before skills exist to fill it; the alternative was omitting the phase and renumbering later, which would have broken installed plugin names a second time.

The prior lifecycle labels remain readable as compatibility aliases — see the compatibility section of [the shared protocol](../../system/protocols/skill-declarations.md).

## Expiry Condition

This decision should be revisited when:
- Team structure changes such that domain ownership becomes the primary discovery method
- Skill count forces sub-category splits within phases (e.g., Plan phase exceeds 15-20 skills)
- Usage patterns show users consistently looking for skills by team rather than lifecycle moment

If none triggered by 2027-09-26, review anyway.
