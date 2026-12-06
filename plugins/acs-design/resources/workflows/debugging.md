---
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:25+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Debugging Workflow

Last updated: 2026-09-09

```text
reported symptom
  → diagnosing-bugs builds a red-capable command
  → minimize reproduction
  → rank and test hypotheses
  → add regression test at the correct seam
  → apply minimal fix
  → rerun original reproduction and project checks
  → improve-codebase-architecture when no stable seam exists
```

The active effort’s `diagnosis.md` stores the symptom, reproduction command, evidence, confirmed cause, and verification. Temporary instrumentation is removed before closeout.

Link the diagnosis and regression evidence to the canonical change/task and affected criterion or preservation invariant. Raw experiments remain Run Context; retain cause, fix revision/diff, environment, final check results, failures and omissions in Change Context before cleanup. The [coordinator](../protocols/context-coordination.md) applies status and freshness transitions.
