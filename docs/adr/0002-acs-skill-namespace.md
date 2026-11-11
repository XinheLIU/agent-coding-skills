# Namespace every skill with an `acs-` prefix

Last updated: 2026-11-11

Change: IMPROVEMENT-PLAN — naming strategy
Status: accepted
Basis: shipped in `17c3eb2`, tagged `v0.4.0`; 44 skill packages under `system/skills-src/` all carry the prefix
affects: every skill `name`, `system/skills/` symlinks, `catalog/skill-set.json`, host invocation syntax
supersedes: the per-skill renaming table proposed in the improvement plan

Agents selecting a skill by name confused this suite's skills with similarly-named reference skills from other collections — `write-prd`, `spec`, `prototype`, `interaction-design`, `tdd` and a dozen others are generic enough to collide. Every skill takes a uniform `acs-` prefix, so the suite is identifiable from the name alone.

## Alternatives Considered

| Alternative | Pros | Cons | Why Rejected |
|---|---|---|---|
| Per-skill semantic renaming (define-outcomes, settle-requirements, challenge-approach) | Each name remains unique, no prefix needed | Distorts names to carry namespace info, only defends against known collisions, requires case-by-case decisions | Makes worse descriptions: "settle-requirements" less clear than "spec" |
| No prefix, rely on plugin/host namespace | No change to skill names | Collision responsibility pushed to host layer, inconsistent across hosts | Doesn't solve agent selection confusion at skill invocation time |
| Longer semantic prefix (agent-coding-system-) | More descriptive namespace | Verbose, increases description budget pressure | `acs-` is sufficient for disambiguation |

## Consequences

The prefix is part of the skill `name`, not a host concept. Neither `/`, `$`, nor a host or plugin namespace becomes part of it — hosts add their own invocation syntax around the ID. See [the harness architecture](../../system/docs/harness-architecture.md).

External skill names and protocol selectors such as `research.question` are unchanged; the prefix applies to this suite's skills only.

## Expiry Condition

This decision should be revisited when:
- Publishing to an external registry that enforces namespace conflicts (e.g., central skill marketplace)
- Prefix collision emerges with another widely-used skill suite using `acs-`
- Skill description budget becomes critically constrained and prefix bytes matter

If none triggered by 2027-09-26, review anyway.
