# Roadmap

Status: DRAFT. Small, reviewable milestones. Each milestone lists
prerequisites and a simple acceptance outcome. CI may be added as supporting
work but must not block the engineering experiments.

Lifecycle and V&V references: ISO/IEC/IEEE 15288:2023 and IEEE 1012-2024.
They inform process thinking only; this repository does not claim
conformance.

## Milestones

### M1. Blueprint

- Prerequisite: none.
- Deliverable: `docs/framework-blueprint.md` reviewed.
- Acceptance: implemented vs planned is accurate; workflow, verification
  levels, authoring options, and evidence boundaries are agreed; open
  decisions are listed.

### M2. Requirements and functional-unit workflow

- Prerequisite: M1 and a real idea or use case.
- Deliverable: filled `docs/requirements.md` and `docs/assumptions.md`;
  functional units and interfaces defined.
- Acceptance: at least one use case has testable requirements, named
  verification methods, and recorded risks and open questions. No invented
  requirements.

### M3. Early schematic-authoring experiment

- Prerequisite: a minimal, requirements-bound functional unit. This need not
  wait for all of M2 and may run alongside the rest of M2.
- Deliverable: a recorded A/B experiment (connection table plus manual entry
  vs. one code-generated candidate) with the measurable outputs from the
  blueprint.
- Acceptance: times, review findings, one design-change and regeneration
  result, human-edit survival, limitations, and a human decision are
  recorded. No permanent backend is chosen without evidence.

### M4. Source/component evidence and BOM improvements

- Prerequisite: M2; M3 if a unit is authored.
- Deliverable: evidence records for selected parts; BOM stages progressed;
  validator gaps (duplicate references, numeric quantity, required review
  fields) addressed or explicitly deferred with rationale.
- Acceptance: each selected part has a source URL, page or section, revision,
  and date; open BOM issues are tracked.

### M5. Integration between units

- Prerequisite: at least two reviewed units.
- Deliverable: integration review record; interface and netlist checks.
- Acceptance: interfaces, netnames, connectors, and power are verified and
  recorded; mismatches are resolved or documented.

### M6. PCB and prototype manufacturing package

- Prerequisite: integrated design, fabrication profile, reviewed layout.
- Deliverable: human-approved prototype package with, as applicable, Gerbers,
  NC drill, fabrication/stackup notes, the BOM variant, assembly/CPL data,
  and revision identification.
- Acceptance: schematic ERC and PCB DRC clean on the named revision, using a
  locally verified DRC procedure with filled zones; if that is not possible,
  a validated alternative plus a human-approved exception. Record ignored
  checks, exclusions, and the applicable rule profile. Unresolved
  verification blocks release. `docs/manufacturing-release-checklist.md`
  completed; generated outputs inspected; human approval recorded.

### M7. Bring-up, system testing, and production lifecycle

- Prerequisite: prototype units fabricated and assembled.
- Deliverable: bring-up and test records; production release gate; lifecycle
  monitoring.
- Acceptance: unit, integration, and system test results recorded against
  requirements; validation against intended use; production release decision
  and engineering-change and retirement process defined.

## Supporting work (non-blocking)

- CI for repository tests and `git diff --check`.
- Report and evidence templates.
- Documentation upkeep.

CI and tooling must not gate M2–M7; the experiments and human reviews are the
critical path.

## Open architectural decisions

- Schematic source of truth and regeneration policy.
- Evidence storage format and retention.
- Boundary between online agent, local tools, and human reviewer.
- Whether to adopt a circuit-as-code tool, and which.
- Manufacturing export and release-gate ownership.
