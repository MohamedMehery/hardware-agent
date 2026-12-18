# Framework Blueprint

Status: DRAFT. This is an intended lightweight workflow, not a completed
platform. The KiCad project in this repository is an unpopulated smoke-test
fixture, not a real hardware design.

## Implemented now

- `tools/run_checks.py` — local KiCad ERC/DRC runner (JSON and log reports).
- `tools/export_bom.py` — KiCad BOM export in review and release modes.
- `tools/validate_bom.py` — structural BOM field-presence validation only.
- `tests/test_bom_validator.py` — L1 unit tests (no KiCad).
- `tests/test_invalid_outline.py` — L3 integration test (real KiCad, invalid fixture).
- `tests/agent-evals/` — manual agent-response review fixtures (no automated scoring).
- Documentation and records: `docs/requirements.md`, `docs/assumptions.md`,
  `docs/bom-policy.md`, release and BOM checklists, `compliance/`,
  `.agents/skills/`.

## Planned, not implemented

- Manufacturing-file export and any automated production release.
- MCP integration.
- Duplicate-reference and numeric-quantity BOM validation.
- Any schematic generation or CAD editing backend.
- Simulation, hardware test automation, and cloud access to local KiCad.

## Workflow

The workflow is iterative. Each stage ends with a recorded result and, where
marked, a human gate. A later stage may reopen an earlier one.

1. **Idea, use case, requirements, risks.** Record intended function,
   interfaces, power, mechanical constraints, production context, target
   markets, and radio or mains involvement in `docs/requirements.md` and
   `docs/assumptions.md`. Unknowns stay open; do not invent requirements.
2. **Source evidence.** Collect manufacturer datasheets, reference manuals,
   pinouts, package drawings, and lifecycle or compliance declarations.
   Record source, page or section, revision, and date checked.
3. **Architecture and component selection.** Define functional units,
   interfaces, and candidate parts with rationale. Review critical pin mapping
   against manufacturer evidence, not assumption.
4. **Circuit-unit design and review.** Design one unit at a time and review
   it against requirements. A unit can be reviewed before integration even if
   integrated or physical tests are still pending.
5. **Schematic integration and interface verification.** Integrate units and
   verify interfaces, netnames, connectors, and power. Run schematic ERC;
   where applicable, use schematic parity to compare the PCB against the
   schematic. These check representation consistency, not the correctness of
   the electrical intent.
6. **PCB constraints, layout, pre-fabrication checks.** Set stackup,
   clearances, fabrication limits, and DRC rules. After layout, run PCB DRC.
   Resolve the current zone-refill limitation before trusting DRC for a board
   with copper zones.
7. **Prototype manufacturing package (human gate).** A human approves the
   named revision and variant. Generate fabrication outputs only after the
   release checklist and fabricator requirements are reviewed. Outputs
   include, as applicable: Gerbers, NC drill, fabrication/stackup notes, the
   BOM variant, assembly/CPL data, and revision identification.
8. **Fabrication, assembly, bring-up.** Record assembly data, DNP decisions,
   and bring-up observations.
9. **Hardware testing.** Unit, integration, and system tests as applicable,
   with evidence records.
10. **Design correction and production release (human gate).** Correct and
    re-verify. Production release is a separate, higher-evidence gate.
11. **Lifecycle monitoring.** Track component lifecycle, engineering changes,
    and retirement. A change reopens the affected stages.

**Prototype release vs production release.** A prototype package supports
building and testing a small number of units. Production release requires the
full review evidence, resolved open issues, and human approval. Neither is
implied by a clean schematic ERC or PCB DRC, or a successful BOM export.

## Verification levels

| Level | Scope | Example evidence |
|---|---|---|
| Framework software tests | This repository's Python tooling | unittest results, `git diff --check` |
| Hardware unit/block design review and testing | One functional unit | Schematic review record, unit test data |
| Hardware integration verification | Interfaces between units | Netlist and interface checks, integration record |
| System verification | Complete assembled system | System test procedure and results |
| Validation against intended use | Real use case and environment | Validation plan, use results, human decision |

Levels are not a waterfall. A unit may be reviewed and tested at the unit
level before the integrated design exists, while integration or system tests
remain pending. A pass at a lower level does not satisfy a higher level.

## Status vocabulary

- `OPEN`: required input is missing or undecided; work may be defined but
  cannot be concluded.
- `BLOCKED`: work cannot proceed until a named dependency or decision is
  resolved.
- `FINDING`: a check or review identified a defect or inconsistency requiring
  resolution or a formally accepted exception.
- `PASS_WITH_EVIDENCE`: the check passed and its evidence is recorded, with
  scope and limitations stated.
- `NOT_ASSESSED`: no assessment has been performed; no conclusion may be
  drawn.
- `HUMAN_APPROVAL_REQUIRED`: evidence is complete enough for a human decision;
  the agent must not decide.

## Schematic authoring candidates

No backend is selected or tested in this repository. Evaluate candidates
against one small functional unit before adopting one.

**A. Agent-produced connection tables for manual KiCad entry.** The agent
produces references, pins, nets, and values; a human enters them in KiCad.
Low automation, full human control, readable result.

**B. Circuit-as-code generation.** A script describes the circuit and
generates a netlist or schematic; SKiDL is a candidate. Faster iteration, but
it adds a generator and a regeneration workflow.

**C. Independently evaluated CAD editing adapter.** A tool edits KiCad files
directly after separate evaluation. Highest automation, highest risk of
corrupting files or bypassing KiCad's own consistency checks.

Common review points:

- Netlist matching confirms that two representations agree. It does not
  confirm that the electrical design intent is correct.
- Critical pin mapping must be reviewed against manufacturer evidence.
- Symbol, pin, footprint, and exact MPN relationships must be reviewed.
- Generated schematic readability matters; an unreadable schematic is hard to
  review and hand off.
- Human edits, regeneration, stable references, and overwrite risk require
  an explicit source-of-truth decision: which artifact is authoritative, and
  when regeneration is allowed.

Do not claim a candidate has been tested here unless a record in this
repository shows it was.

## Evidence and responsibility

Use lightweight records. At minimum: requirement or unit ID, source, relevant
page or section, revision, assumptions, result, reviewer, and open issues.

| Actor | Can | Cannot |
|---|---|---|
| Online agent | Reason about documents it is given; draft reviews; compare representations | Access local KiCad, private files, or the local machine unless explicitly provided; run hardware tests; approve release |
| Local tools | Run ERC/DRC, export BOM, validate structure, run repository tests, and compare or calculate against supplied, sourced ratings | Independently establish source authenticity, part stock, or the correctness of the engineering model |
| Human reviewer | Approve requirements, architecture, release, and validation; judge evidence | Delegate responsibility for safety or compliance decisions |

Deterministic tools can compare or calculate against supplied, sourced
ratings, but they cannot independently establish source authenticity or the
correctness of the engineering model.

ERC/DRC, simulation, BOM export, and AI review do not by themselves establish
product safety, manufacturing approval, or regulatory compliance.

## Early practical experiment

Compare two authoring paths for the **same** small functional unit:

- **A.** Agent-generated connection table plus manual KiCad schematic entry.
- **B.** One code-generated schematic candidate for the same unit.

Do not implement this in the blueprint deliverable. Do not choose electrical
values or components without requirements and evidence.

Measurable outputs:

- Time to produce a reviewable unit.
- Time for human review and corrections.
- Connectivity and symbol/pin/footprint mapping findings.
- Result of one design change and regeneration.
- Repeated-generation stability and diff behavior, especially for the SKiDL
  candidate: identical inputs should produce identical output, and diffs
  should be reviewable.
- Whether human edits survive or are overwritten.
- Known limitations and a human decision.

The decision is human and local to that experiment. It does not by itself
select a permanent backend.

## References

- ISO/IEC/IEEE 15288:2023, *Systems and software engineering — System life
  cycle processes*. ISO/IEC/IEEE. https://www.iso.org/standard/81702.html
  Lifecycle reference only; not a claim of conformance. (checked 2026-12-17)
- IEEE 1012-2024, *IEEE Standard for System, Software, and Hardware
  Verification and Validation*. IEEE.
  https://ieeexplore.ieee.org/document/11134780 V&V reference only; not a
  claim of conformance. (checked 2026-12-17)
- KiCad 10 CLI manual: https://docs.kicad.org/10.0/en/cli/cli.html (checked 2026-12-17)
- SKiDL (candidate circuit-as-code tool): https://github.com/devbisme/skidl (checked 2026-12-17)
