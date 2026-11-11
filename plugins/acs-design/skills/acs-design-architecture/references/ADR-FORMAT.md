---
derived: true
generator: scripts/build-plugins.py
source_commit: 348af1fa8dcd303fb92265a17e36ddd7febaf0d8
generated_at: 2026-11-11T13:39:52+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# ADR Format

Last updated: 2026-09-25

ADRs live in `docs/adr/` and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc.

Preserve the configured decision-record home. Create `docs/adr/` lazily only when an ADR is warranted. Consequential accepted choices that do not warrant an ADR still belong beside the accepted design/change.

ADRs are historical Persistent Changes under [the shared protocol](../../../resources/protocols/skill-declarations.md). Link the canonical change when applicable, consumed premise revisions, affected scope, and related contracts. Preserve previous decisions; `supersedes` records a replacement, while freshness is assessed separately from acceptance status. Update applicable System State when architecture boundaries change.

## Template

```md
# {Short title of the decision}

Last updated: YYYY-MM-DD

Change: {canonical ID/reference when applicable}
Status: {proposed | accepted | superseded}
Basis: {premise references and consumed revisions}
affects: {scope}

{1-3 sentences: what's the context, what did we decide, and why.}
```

That's it. An ADR can be a single paragraph. The value is in recording *that* a decision was made and *why* — not in filling out sections.

## Optional sections

Only include these when they add genuine value. Most ADRs won't need them.

- **Status** frontmatter (`proposed | accepted | deprecated | superseded by ADR-NNNN`) — useful when decisions are revisited
- **Considered Options** — only when the rejected alternatives are worth remembering
- **Consequences** — only when non-obvious downstream effects need to be called out

## Numbering

The coordinator allocates the next ID in the existing numbering scheme under serialized writes, rereading before allocation; concurrent authors do not independently claim the same number.

## When to offer an ADR

All three of these must be true:

1. **Hard to reverse** — the cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will look at the code and wonder "why on earth did they do it this way?"
3. **The result of a real trade-off** — there were genuine alternatives and you picked one for specific reasons

If a decision is easy to reverse, skip it — you'll just reverse it. If it's not surprising, nobody will wonder why. If there was no real alternative, there's nothing to record beyond "we did the obvious thing."

### What qualifies

- **Architectural shape.** "We're using a monorepo." "The write model is event-sourced, the read model is projected into Postgres."
- **Integration patterns between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target. Not every library — just the ones that would take a quarter to swap out.
- **Boundary and scope decisions.** "Customer data is owned by the Customer context; other contexts reference it by ID only." The explicit no-s are as valuable as the yes-s.
- **Deliberate deviations from the obvious path.** "We're using manual SQL instead of an ORM because X." Anything where a reasonable reader would assume the opposite. These stop the next engineer from "fixing" something that was deliberate.
- **Constraints not visible in the code.** "We can't use AWS because of compliance requirements." "Response times must be under 200ms because of the partner API contract."
- **Rejected alternatives when the rejection is non-obvious.** If you considered GraphQL and picked REST for subtle reasons, record it — otherwise someone will suggest GraphQL again in six months.
