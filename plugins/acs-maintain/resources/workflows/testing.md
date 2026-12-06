---
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:31+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Testing Workflow

Last updated: 2026-09-25

```text
codebase-design identifies the public seam
  → acs-tdd runs one red/green behavior slice
  → project checks verify the integrated change
  → acs-review-code-quality checks standards and spec fidelity
  → acs-analyze-test-gaps audits critical behavior coverage
```

Tests observe behavior through agreed public seams and canonical acceptance criteria. Use [engineering context](../protocols/engineering-memory.md): retain criterion → test/evidence → revision mappings, environment assumptions, failures, skips, omissions, and scoped readiness. Planning/raw output is Run Context; final evidence is Change Context. Canonical ticket status stays in its tracker.

The [coordinator](../protocols/context-coordination.md) records evidence and propagates scoped freshness; Testing determines its meaning. Missing criteria block readiness claims while independent baseline analysis can continue. Changed code/contracts/environment require affected checks to be reassessed.
