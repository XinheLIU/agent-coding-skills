---
derived: true
generator: scripts/build-plugins.py
source_commit: 6148844f14c15dc5dac35ca3a3bec4d79cbe5975
generated_at: 2026-12-06T00:19:30+08:00
authority: "Code-first. If this conflicts with system/, regenerate from system/."
---

# Design Fidelity Verification Checks

Last updated: 2026-11-11

This reference defines the five verification check categories and their evidence requirements for `acs-verify-design-fidelity`.

---

## Check Categories

### 1. ADR Constraint Verification

**Purpose:** Verify that code follows constraints specified in Architecture Decision Records.

**Input:** ADRs from `docs/adr/*.md` and `docs/changes/<change-id>/decisions/*.md` referenced in technical-design.md ARC section.

**Procedure:**

For each ADR with implementation constraints:

1. **Extract constraints** from Decision and Consequences sections:
   - Implementation patterns required (e.g., "use Repository pattern for all data access")
   - Technology choices (e.g., "PostgreSQL for relational data")
   - Architectural boundaries (e.g., "no direct database access from controllers")
   - Quality attributes (e.g., "all API calls timeout after 30s")

2. **Identify affected code** based on ADR scope

3. **Inspect code** for constraint enforcement:
   - Search for violations (direct database access when repository required)
   - Check for required patterns (timeout configuration present)
   - Verify technology usage (correct database client used)

4. **Quote evidence:** `file:line` with verbatim code showing:
   - Constraint followed: code using required pattern
   - Constraint violated: code bypassing required pattern
   - Constraint partial: mixed compliance

**Status definitions:**

- `FOLLOWED`: Constraint enforced in all inspected locations
- `VIOLATED`: Constraint clearly broken (direct violation found)
- `PARTIAL`: Constraint followed in some places but violated in others
- `UNVERIFIABLE`: Cannot determine from static code inspection alone

**Example finding:**

```
ID: FND-FID-1
Sev: P0
Conf: 9/10
Design Item: ADR-003 (coordinated writes)
Finding: OrderService writes directly to database without using coordinator
Evidence: src/orders/service.ts:45 `await db.orders.update({id}, data)`
Status: open
Routed to: design_modules
```

---

### 2. Module Boundary Verification

**Purpose:** Verify that code respects module responsibilities and dependency rules defined in MOD section.

**Input:** `## Modules & Interfaces (MOD)` from technical-design.md.

**Procedure:**

For each MOD-n module:

1. **Check responsibility alignment:**
   - Read stated responsibility (e.g., "MOD-2 Orders: order lifecycle management")
   - Verify actual code location matches (e.g., `src/orders/` contains order logic)
   - Flag misplaced code (order logic in billing module)

2. **Verify dependency rules:**
   - Extract dependency constraints (e.g., "Billing depends on Orders via interface only")
   - Check import statements for violations
   - Flag reverse dependencies (Orders importing from Billing when design forbids it)
   - Flag internal access (Billing importing Orders internal classes instead of interface)

3. **Check interface usage:**
   - Verify defined interfaces exist in code
   - Check modules use interfaces rather than direct internal access

**Status definitions:**

- `FOLLOWED`: Module boundaries respected, dependencies correct
- `VIOLATED`: Boundary violation found (wrong dependency direction, internal access)
- `PARTIAL`: Mostly correct but some violations exist
- `UNVERIFIABLE`: Module boundaries unclear in code

**Example finding:**

```
ID: FND-FID-2
Sev: P1
Conf: 10/10
Design Item: MOD-2 (Orders module) dependency rule
Finding: Billing module imports Orders internal implementation class
Evidence: src/billing/invoice.ts:12 `import { OrderRepository } from '../orders/repository'`
Status: open
Routed to: refactoring
```

---

### 3. Contract and Invariant Verification

**Purpose:** Verify that code enforces invariants and pre/postconditions defined in CON section.

**Input:** `## Contracts & Correctness (CON)` from technical-design.md.

**Procedure:**

For each CON-n item:

1. **Extract the invariant or condition:**
   - Invariant: "order.total >= 0 always"
   - Precondition: "user must be authenticated before accessing orders"
   - Postcondition: "order status must be CREATED after successful creation"
   - Trust boundary: "external input must be validated before use"

2. **Check enforcement in code:**
   - Invariants: validation in constructor/setters, assertions, guards
   - Preconditions: checks at function entry, middleware, decorators
   - Postconditions: checks before return, database constraints
   - Trust boundaries: input validation, sanitization

3. **Verify error semantics:**
   - Correct error types thrown (e.g., `ValidationError` not generic `Error`)
   - Error handling paths exist
   - Error messages match design

**Status definitions:**

- `FOLLOWED`: Invariant/condition enforced at all entry points
- `VIOLATED`: No enforcement found
- `PARTIAL`: Enforced in some paths but missing in others
- `UNVERIFIABLE`: Cannot verify without runtime execution

**Example finding:**

```
ID: FND-FID-3
Sev: P1
Conf: 8/10
Design Item: CON-1 (order total invariant)
Finding: Order model allows negative total; no validation in constructor or setters
Evidence: src/orders/model.ts:30-50 (entire Order class, no validation logic present)
Status: open
Routed to: implementation
```

---

### 4. Design Pattern Verification

**Purpose:** Verify that named design patterns are correctly implemented.

**Input:** Pattern names mentioned in ARC or MOD sections (e.g., "Repository pattern", "Factory pattern", "Observer pattern").

**Procedure:**

For each named pattern:

1. **Identify pattern specification:**
   - Canonical structure (e.g., Repository: interface + concrete implementation + client uses interface)
   - Key participants (e.g., Subject, Observer in Observer pattern)
   - Required relationships

2. **Locate pattern implementation in code**

3. **Check correctness:**
   - All participants present
   - Relationships correct
   - Pattern not partially implemented (e.g., repository without interface)
   - Pattern applied consistently (not mixed with direct access)

4. **Verify usage:**
   - Pattern used where design specified
   - No pattern bypassing (e.g., direct database access when repository exists)

**Status definitions:**

- `FOLLOWED`: Pattern correctly implemented and consistently used
- `VIOLATED`: Pattern absent, incorrect, or bypassed
- `PARTIAL`: Pattern partially implemented or inconsistently used
- `UNVERIFIABLE`: Pattern structure unclear from code

**Example finding:**

```
ID: FND-FID-4
Sev: P2
Conf: 7/10
Design Item: Repository pattern (ARC-2)
Finding: OrderRepository exists but has no interface; clients depend on concrete class
Evidence: src/orders/repository.ts:1 (no interface export), src/orders/service.ts:5 `import { OrderRepository }`
Status: open
Routed to: refactoring
```

---

### 5. Layer Separation Verification

**Purpose:** Verify that code respects layer boundaries if layers are explicitly defined in design.

**Input:** Layer definitions from technical-design.md or architectural documentation. Only applicable if layers are **explicitly defined** in the design (e.g., "presentation/business/data layers" or "product/business/foundation layers").

**Procedure:**

If no explicit layer model defined in design:
- Skip this check
- Report: "No explicit layer model defined in design"

If layers are defined:

1. **Extract layer definitions and rules:**
   - Layer names and purposes
   - Dependency rules (e.g., "presentation depends on business, business depends on data; no reverse dependencies")
   - Module-to-layer assignments

2. **Check module placement:**
   - Verify each module is in its declared layer
   - Flag misplaced modules

3. **Verify dependency direction:**
   - Check imports follow allowed dependency direction
   - Flag reverse dependencies (data layer importing from business layer)
   - Flag layer-skipping (presentation directly importing data layer, bypassing business)

**Status definitions:**

- `FOLLOWED`: All modules in correct layers, dependencies follow rules
- `VIOLATED`: Layer boundary violation found
- `PARTIAL`: Mostly correct with some violations
- `UNVERIFIABLE`: Layer assignments unclear

**Example finding:**

```
ID: FND-FID-5
Sev: P1
Conf: 9/10
Design Item: Layer separation (data → business → presentation)
Finding: Presentation layer (OrderController) directly imports data layer (OrderRepository), bypassing business layer
Evidence: src/presentation/orders/controller.ts:3 `import { OrderRepository } from '../../data/orders/repository'`
Status: open
Routed to: design_architecture
```

---

## Output Format

### Report Structure

Create `docs/changes/<change-id>/verification/design-fidelity.md`:

```markdown
# Design Fidelity Verification — <change-id>

Last updated: YYYY-MM-DD  
Consumed: technical-design.md@<revision> · Code baseline: <commit>

## Overview

Scope: <files/modules assessed>  
Design sections: ARC, MOD, CON · ADRs: <count>  
Verified: <number> design items

| Category | Total | Followed | Violated | Partial | Unverifiable |
| --- | --- | --- | --- | --- | --- |
| ADR Decisions | 3 | 2 | 1 | 0 | 0 |
| Module Boundaries | 5 | 4 | 0 | 1 | 0 |
| Contracts & Invariants | 8 | 6 | 1 | 1 | 0 |
| Design Patterns | 2 | 2 | 0 | 0 | 0 |
| Layer Separation | 0 | — | — | — | — |

**Verdict:** ALIGNED | DIVERGENT | CRITICALLY DIVERGENT

**Next action:** <one specific action>

## Findings Ledger

| ID | Sev | Conf | Design Item | Finding | Evidence | Status | Routed to |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FND-FID-1 | P0 | 9/10 | ADR-003 | OrderService writes directly without coordinator | src/orders/service.ts:45 | open | design_modules |
| FND-FID-2 | P1 | 10/10 | MOD-2 | Billing imports Orders internals | src/billing/invoice.ts:12 | open | refactoring |
| FND-FID-3 | P1 | 8/10 | CON-1 | No validation for order.total >= 0 | src/orders/model.ts:30-50 | open | implementation |

## ADR Decision Verification

### ADR-003: Coordinated writes

**Constraint:** All writes to shared state must use the coordinator's serialized write mechanism.

**Status:** VIOLATED

**Evidence:**
- `src/orders/service.ts:45`: `await db.orders.update({id}, data)` — direct database write without coordinator
- Expected: `await coordinator.write('orders', ...)`

**Routing:** design_modules — need to clarify whether Orders module is exempt or needs refactoring

---

### ADR-001: Repository pattern

**Constraint:** All data access must use Repository interfaces, no direct ORM/database access.

**Status:** FOLLOWED

**Evidence:**
- `src/orders/service.ts:20-25`: All database operations through `OrderRepository` interface
- `src/billing/service.ts:30-40`: All invoice operations through `InvoiceRepository` interface
- No direct database imports found in service layer

---

## Module Boundary Verification

### MOD-2: Orders module

**Responsibility:** Order lifecycle management, order validation, order state transitions

**Location:** `src/orders/` ✓

**Dependencies:**
- Should depend on: Foundation, Payment (interface only)
- Should NOT depend on: Billing

**Status:** PARTIAL

**Evidence:**
- ✓ Correct dependency on Payment interface: `src/orders/service.ts:5` imports `IPaymentService`
- ✗ Billing module imports Orders internals: `src/billing/invoice.ts:12` imports `OrderRepository` directly

**Routing:** refactoring — Billing should use Orders public interface, not internal repository

---

## Contract & Invariant Verification

### CON-1: Order total invariant

**Invariant:** `order.total >= 0` must hold at all times

**Status:** VIOLATED

**Evidence:**
- `src/orders/model.ts:30-50`: Order class with `total` property but no validation
- Constructor accepts any number: `constructor(data: OrderData) { this.total = data.total; }`
- No setter validation
- No guard clauses

**Routing:** implementation — Add validation in Order constructor and setters

---

## Design Pattern Verification

### Repository pattern (ARC-2)

**Expected:** Interface + implementation separation, clients depend on interface

**Status:** PARTIAL

**Evidence:**
- ✓ Repository implementations exist: OrderRepository, InvoiceRepository
- ✗ No interface extraction: `src/orders/repository.ts` exports only concrete class
- ✗ Service depends on concrete: `src/orders/service.ts:5` imports `OrderRepository` class

**Routing:** refactoring — Extract IOrderRepository interface, update imports

---

## Layer Separation Verification

No explicit layer model defined in design. Skipped.

---

## Appendix: Unverified Findings

(Findings with confidence ≤ 5/10, excluded from verdict)

None.
```

---

## Evidence Requirements

### Quoting Rules

From the review evidence gate in [engineering-memory.md](../../../resources/protocols/engineering-memory.md):

1. **Quote the motivating line** — `file:line` with verbatim source text
2. **No quote = unverified** — confidence ≤ 5/10, appendix only
3. **Never invent** — no line numbers or quotes from imagination
4. **Inspected means read** — you must have actually read the file

### Confidence Levels

| Confidence | Meaning | Requirements |
| --- | --- | --- |
| 9-10/10 | Code verified | Direct quote shows violation/compliance clearly |
| 7-8/10 | Strong pattern | Multiple consistent indicators |
| 5-6/10 | Medium | Some evidence but incomplete |
| ≤4/10 | Weak | Speculation, appendix only |
| ≤5/10 unquoted | Unverified | No direct evidence, appendix only |

### Status Definitions

| Status | Meaning | Evidence required |
| --- | --- | --- |
| `FOLLOWED` | Design decision enforced in all inspected locations | Quote showing correct implementation |
| `VIOLATED` | Design decision clearly broken | Quote showing violation |
| `PARTIAL` | Mixed compliance | Quotes showing both compliance and violations |
| `UNVERIFIABLE` | Cannot determine from static inspection | Explanation of why unverifiable + next check |

---

## Verdict Rules

### ALIGNED

Requirements (all must be true):
- Zero P0 violations
- ≥80% of checked items status FOLLOWED
- No systematic pattern of violations

### DIVERGENT

Triggers (any one):
- One or more P0 violations exist
- 50-80% of checked items show VIOLATED or PARTIAL status
- Clear pattern of design bypassing

### CRITICALLY DIVERGENT

Triggers (any one):
- Multiple P0 violations (≥3)
- Core architectural decisions violated (e.g., fundamental module boundaries broken)
- Design and implementation fundamentally misaligned

---

## Common Pitfalls

1. **No quote = unverified:** Don't claim a violation without quoting the actual code
2. **Don't confuse bugs with design violations:** A bug is incorrect behavior; a design violation is ignoring an accepted design decision
3. **Design must exist first:** Can't verify fidelity if there's no design to check against
4. **Static limitations:** Some checks require runtime execution (mark UNVERIFIABLE with reason)
5. **Context matters:** Code written before ADR existed isn't a violation (note as "predates design")
