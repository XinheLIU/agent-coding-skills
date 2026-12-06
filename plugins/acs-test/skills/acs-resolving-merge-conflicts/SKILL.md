---
name: acs-resolving-merge-conflicts
description: Use when Git state or conflict markers show an active merge or rebase conflict.
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:30+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Resolving Merge Conflicts

Last updated: 2026-10-23

## Context contract

```yaml
context:
  requires: [source.conflict_state]
  retrieves: [change.requirements, design.relevant_decisions, source.both_intents]
  produces: [change.conflict_resolution_evidence]
  updates: [source.conflicted_files]
  invalidates: [verification.for_changed_code, context.affected_dependents]
  handoff_to: [testing, coordinator]
```

Shared semantics: [shared protocol](../../resources/protocols/skill-declarations.md#skill-declarations); shared execution: [Coordination](../../resources/protocols/context-coordination.md). Apply their memory ownership and save-before-handoff rules; existing authorization persists. For human reports or review feedback, use [Presenter](../../resources/protocols/presenter.md); source records retain authority.


Inspect Git state, conflicting files, commits, source issues/specs, and relevant shared memory. For each hunk, state both intents and preserve both when compatible. When incompatible, choose the result that matches the operation’s stated goal and report the trade-off. Do not invent unrelated behavior.

Run the repository’s checks after resolving. Stage files only as required to mark conflicts resolved. Continue or commit only when the user’s request authorizes completing that Git operation; never create an unrelated commit automatically.

If the operation’s intent cannot be established, stop with the exact unresolved choice instead of guessing or aborting destructively.
