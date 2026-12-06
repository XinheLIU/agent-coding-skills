# Context Skills

Last updated: 2026-12-05

The [shared protocol](../../protocols/skill-declarations.md) defines **Working Memory** for a run and **Persistent Memory** across runs (Intent, Current, Changes). The [Presenter](../../protocols/presenter.md) produces derived human views; decisions and exact reviewed content remain Persistent. Product HTML and design prototypes keep their canonical roles. Retain required records before cleaning Working. [Context placement](../../protocols/context-placement.md) decides whether a record belongs to a run, a project or a shared workspace; the setup and sync skills carry a workspace mode for the multi-repository and monorepo cases.

| Skill | Use it for | HTML Output |
| --- | --- | --- |
| `acs-init-context` | Configure routing and canonical homes when absent; confirms the configuration before writing. Workspace mode sets up a home repository or declares monorepo boundaries | `context-setup-YYYY-MM-DD.html` |
| `acs-sync-context` | Audit every document into its memory class, confirm the plan, then reconcile drift and retention — including cleanup of a messy document tree (run init first when routing is absent). Workspace mode scans each root and relocates misplaced records | `context-sync-YYYY-MM-DD.html` (Full mode) |
| `acs-translate-agent-context` | Preserve behavior across runtime surfaces | — |
| `acs-engineer-domain-model` | Maintain shared terminology and consequential ADRs | — |
| `acs-create-readme` | Author or revamp the human-facing README from repository evidence | — |
| `acs-manage-context` | Compatibility entry for older callers | — |

**Context status dashboard:** Run `python3 scripts/generate-context-status.py` or `python3 scripts/generate-presenter.py --all` to generate `.scratch/presenter/context-status.html` showing current configuration, active runs, recent syncs, and warnings.

The [coordinator](../../protocols/context-coordination.md) resolves identities and paths, serializes shared writes, binds runtime capabilities, and applies proposed transitions. Domain skills own their judgments and evidence.
