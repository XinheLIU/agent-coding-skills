---
protocol: acs:layer-model
version: 1.0.1
status: stable
canonical: https://github.com/XinheLIU/agent-coding-skills/blob/main/system/protocols/layer-model.md
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:32+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Three-Layer Concern Model

Last updated: 2026-12-05

## Purpose

This protocol defines three concern layers that clarify where product concerns end and engineering concerns begin. It **overlays** the existing [domain ownership](skill-declarations.md#domain-ownership) table and [lifecycle phases](../workflows/README.md) without replacing them.

The model provides vocabulary and conceptual boundaries that help distinguish:
- What capabilities exist vs. how they're delivered vs. how they're built
- Product decisions vs. business design vs. engineering implementation
- When to hand off between different kinds of work

These are concern layers: they classify the kind of work a decision is. They are not the context layers (`agent`, `record`, `human`, `derived`, `private`) or the placements (`run`, `project`, `workspace`) of [the context placement protocol](context-placement.md), which decide what role a document plays and which repository holds it.

## The Three Layers

### Product Layer (产品层)

**Concern:** *What* capabilities exist, *who* uses them, *why* they matter

**Questions answered:**
- What problems do users have?
- What capabilities solve those problems?
- What's in scope vs. out of scope for this change?
- What's the priority and commitment level?
- Who are the users and what jobs do they hire the product for?

**Artifacts:**
- `docs/product/<product-slug>/product.html` — capabilities, journeys, personas, gaps
- `docs/changes/<change-id>/spec.md` — requirements, acceptance criteria, scope boundaries
- Product roadmap and priorities

**Skills:** `plan/*` phase
- Discovery: `acs-brainstorm`, `acs-validate-demand`, `acs-map-current-product`
- Definition: `acs-shape-solution`, `acs-define-outcomes`
- Consolidation: `acs-write-prd`

**Outputs:** Requirements with stable requirement IDs, acceptance criteria, scope boundaries, commitment levels

**Hand-off boundary:** Delivers requirements and acceptance criteria to Business Layer (design phase)

---

### Business Layer (业务层)

**Concern:** *How* capabilities are delivered — both experience (user-facing) and structure (system-facing)

**Questions answered:**
- How do users accomplish tasks? (UX flow, interaction patterns)
- How is behavior organized? (modules, boundaries, responsibilities)
- What are the business rules and invariants?
- What domain concepts exist? (domain model, terminology)
- How should components interact? (contracts, interfaces)

**Artifacts:**
- Requirements: `docs/changes/<change-id>/spec.md` — functional requirements, testable criteria
- UX Design: `DESIGN.md` (design tokens), `docs/design/prototype.html` (prototype with flows, states)
- Technical Design: `docs/design/technical-design.md` (ARC/MOD/CON/TST/TRC sections)
- Decisions: `docs/changes/<change-id>/decisions/*.md`, `docs/adr/*.md` — ADRs with rationale

**Skills:** `design/*` phase (three sub-phases)
- Requirements: `acs-settle-requirements` — testable acceptance criteria
- UX: `acs-design-context`, `acs-design-interaction-flow`, `acs-visual-design-variants`, `acs-design-implement`
- Technical: `acs-technical-design` (router), `acs-design-architecture` (ARC), `acs-design-modules` (MOD), `acs-design-contracts` (CON), `acs-design-test-strategy` (TST), `acs-trace-requirements` (TRC)

**Outputs:** Accepted design with wireframes/prototypes, module structure, contracts, invariants, interface definitions, design decisions with rationale

**Hand-off boundary:** Delivers accepted design (wireframes, contracts, module specifications) to Engineering Foundation Layer (build phase)

---

### Engineering Foundation Layer (工程底座层)

**Concern:** *How* the system is built, tested, deployed, and operates

**Questions answered:**
- How is it implemented? (algorithms, data structures, frameworks, dependencies)
- How is it tested? (test strategy, coverage, test pyramid)
- How is it deployed? (infrastructure, environments, CI/CD)
- How is it monitored and debugged? (logging, metrics, tracing)
- How is it maintained? (refactoring, incident response, operations)

**Artifacts:**
- Source code: implementation in chosen languages/frameworks
- Tests: unit, integration, end-to-end test suites
- Infrastructure: deployment configs, CI/CD pipelines, environment definitions
- Operations: runbooks, monitoring dashboards, incident records
- Execution plans: delivery plans, task graphs, work breakdown

**Skills:** `build/`, `test/`, `deploy/`, `maintain/` phases
- Build: `acs-implement`, `acs-plan-delivery`, `acs-tdd`
- Test: `acs-review-code-quality`, `acs-refactor-code`, `acs-analyze-test-gaps`, `acs-verify-design-fidelity`
- Deploy: `acs-ship`, `acs-release`
- Maintain: `acs-diagnose-incident`

**Outputs:** Working, tested, deployed code with operational evidence

**Hand-off boundary:** Delivers verified implementation evidence, completed capabilities back to Product Layer (informs product roadmap and future decisions)

---

## Layer Interaction Rules

### Dependency Direction

```
Product Layer (intent)
    ↓ defines requirements
Business Layer (design)
    ↓ specifies implementation
Engineering Foundation Layer (code)
```

Information flows downward: product defines what, business defines how (experience + structure), engineering implements and operates.

### Feedback Loops

While dependency is downward, feedback flows upward:

- **Engineering → Business:** "This design is infeasible with current technology" (return to design)
- **Business → Product:** "This requirement is underspecified or contradictory" (return to product)
- **Engineering → Product:** "Usage data suggests different user needs" (return to product with evidence)

Feedback requires evidence and routing through proper channels, not silent reinterpretation.

### Handoff Points

Each layer produces durable artifacts that the next layer consumes:

| Handoff | Artifact | Consuming Layer |
| --- | --- | --- |
| Product → Business | Requirements with acceptance criteria (`spec.md`) | Business (design) |
| Business → Engineering | Accepted design (prototype, contracts, module specs) | Engineering (build) |
| Engineering → Product | Usage evidence, capability status, technical constraints | Product (roadmap) |

Handoffs include: change identity, scope, consumed revisions, delta, accepted decisions, unresolved questions, next action (see [handoff envelope](skill-declarations.md#handoff-envelope)).

---

## Mapping to Existing Domain Ownership

The three-layer model overlays the [domain ownership table](skill-declarations.md#domain-ownership):

| Domain (existing) | Primary Layer | Rationale |
|-------------------|---------------|-----------|
| Product | Product Layer | Pure product concern: problems, intent, scope, requirements |
| Design (UX) | Business Layer | How capabilities are experienced by users |
| Design (Technical) | Business Layer | How system is structured to deliver capabilities |
| Implementation | Engineering Foundation | How code is written to realize design |
| Testing | Engineering Foundation | How implementation is verified |
| Refactoring | Engineering Foundation | How code structure is improved |
| DevOps / CI-CD | Engineering Foundation | How system is deployed and operated |

### Cross-Layer Concerns

Some domains touch multiple layers:

**Design spans two aspects:**
- UX Design → Business Layer (how users experience capabilities)
- Technical Design → Business Layer (how system delivers capabilities)
- Both are "how" (delivery), not "what" (capabilities) or "how built" (implementation)

**Requirements sit between Product and Business:**
- `acs-settle-requirements` takes product intent and produces testable behavior
- Converts "what capabilities" (product) into "acceptance criteria" (business contracts)

**Verification spans all three:**
- Product verification: does it meet user needs? (acceptance testing)
- Business verification: does implementation match design? (`acs-verify-design-fidelity`)
- Engineering verification: is code correct? (`acs-review-code-quality`)

---

## Where Boundaries Blur (Intentionally)

### Business ↔ Product Boundary

**`acs-settle-requirements`** sits at the boundary:
- Consumes: product intent (capabilities, acceptance criteria)
- Produces: testable functional requirements (Given/When/Then)
- Both product (what) and business (testable contracts)

This is an intentional handoff point, not a problem.

### Business ↔ Foundation Boundary

**`acs-design-modules`** outputs span both:
- Module responsibilities, interfaces (business concern)
- Suggested file organization, dependency management (engineering concern)

**`acs-design-test-strategy`** also spans:
- What to test, critical paths (business concern)
- How to test, test layers, seams (engineering concern)

These are where design guides implementation but doesn't dictate it. The handoff includes guidance, not mandates.

---

## Layer Violations vs. Healthy Interaction

### Violations (problematic)

- **Product dictating implementation:** "Build it with React and PostgreSQL" (skips Business and Foundation layers)
- **Engineering changing product scope:** Silently dropping a feature because it's hard to implement
- **Design making product decisions:** Changing who the user is or what capabilities exist
- **Product bypassing business:** "Just make the login page blue" (skips design tokens, design system)

### Healthy Interaction (expected)

- **Product constraining business:** "Must work on mobile" (legitimate product constraint)
- **Business constraining engineering:** "Authentication must use OAuth2" (architectural decision)
- **Engineering informing business:** "This pattern causes performance issues" (technical feedback)
- **Product informed by engineering:** "95% of users abandon at this step" (usage data)

The key difference: violations skip layers or override domain ownership; healthy interaction provides constraints and feedback through proper channels.

---

## Usage in Skills

### Skill Authors

When writing a new skill, identify its primary layer:
- If it answers "what capabilities" → Product Layer
- If it answers "how to experience" or "how to structure" → Business Layer
- If it answers "how to build" or "how to operate" → Engineering Foundation Layer

Place the skill in the corresponding lifecycle phase (`plan/`, `design/`, `build/test/deploy/maintain/`).

### Skill Users

When deciding which skill to invoke:
- Need to define scope, requirements, priorities → Product Layer skills
- Need to design experience or technical structure → Business Layer skills
- Need to implement, test, deploy, maintain → Engineering Foundation Layer skills

### Design Verification

`acs-verify-design-fidelity` can optionally verify layer separation if layers are explicitly defined in the design. The check ensures:
- Modules stay in their declared layer
- Dependencies flow in allowed direction (higher → lower, not reverse)
- No layer-skipping (e.g., presentation directly importing data layer)

---

## Relationship to Existing Models

This repository has three organizational models, each serving a different purpose:

| Model | Purpose | Where it lives |
| --- | --- | --- |
| **Lifecycle Phases** | *When* you need a skill (plan → design → build → test → deploy → maintain) | Directory structure (`system/skills-src/`) |
| **Domain Ownership** | *Who* owns which kind of decision (Product/Design/Implementation/Testing/etc.) | `skill-declarations.md` table |
| **Three-Layer Model** | *What kind of concern* (what vs. how-delivery vs. how-built) | This protocol (overlay/vocabulary) |

**These models are compatible:**
- Lifecycle phases = temporal organization (sequence of work)
- Domain ownership = responsibility organization (who decides what)
- Layer model = conceptual organization (nature of the concern)

A skill can be described in all three ways:
- `acs-design-modules`: `design/` phase (when), Design domain (who), Business Layer (what kind)

---

## Example Classification

| Skill | Phase | Domain | Layer | Rationale |
| --- | --- | --- | --- | --- |
| `acs-write-prd` | plan | Product | Product | Defines what capabilities exist and why |
| `acs-design-interaction-flow` | design/ux | Design | Business | Defines how users experience capabilities |
| `acs-design-modules` | design/technical | Design | Business | Defines how system is structured to deliver |
| `acs-implement` | build | Implementation | Engineering Foundation | Implements the designed structure |
| `acs-review-code-quality` | test | Testing | Engineering Foundation | Verifies implementation quality |
| `acs-verify-design-fidelity` | test | Testing | Engineering Foundation | Verifies implementation matches design |

---

## References

- [Domain ownership table](skill-declarations.md#domain-ownership) — formal responsibility model
- [Product memory contract](product-memory.md) — Product Layer artifacts
- [Design memory contract](design-memory.md) — Business Layer artifacts
- [Engineering memory contract](engineering-memory.md) — Engineering Foundation Layer artifacts
- [Design workflow](../workflows/design.md) — three sub-phases of Business Layer
