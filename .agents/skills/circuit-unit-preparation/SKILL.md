---
name: circuit-unit-preparation
description: Prepare one functional circuit unit as a concise, reviewable package for manual schematic entry, marking unknown pins, values, ratings, MPNs, footprints, and sources OPEN or BLOCKED instead of inventing them.
---

# Circuit Unit Preparation

## When to use

Use this skill when asked to prepare a functional circuit unit for schematic
entry and human review. It produces a review package, not a schematic or
netlist file.

Do not use it for BOM review (use `.agents/skills/bom-review/SKILL.md`) or to
interpret ERC/DRC reports (use `.agents/skills/kicad-verification/SKILL.md`).

## Inputs

- The functional-unit description: function, interfaces, and operating
  conditions.
- Linked requirements from `docs/requirements.md` and open assumptions from
  `docs/assumptions.md`.
- Manufacturer sources the reviewer can access: datasheets, pinouts, package
  drawings, reference manuals.
- Complexity and risk context. A simple passive component needs a short
  package; a power or mixed-signal unit needs more review effort.

## Package contents

Produce a concise package with these sections, as short as the complexity
allows:

1. **Unit purpose and linked requirements.** What the unit does and which
   requirement IDs it addresses.
2. **Inputs, outputs, interfaces, operating conditions.** Connectors, nets,
   voltage and current ranges, environmental limits.
3. **Missing or ambiguous information.** Every gap, marked `OPEN` or
   `BLOCKED` with the dependency or decision needed.
4. **Candidate or specified components.** Exact MPN only when it is known and
   sourced; otherwise `OPEN`.
5. **Pin-to-net connection table.** Suggested header:

       Ref | Pin function/name | Physical pin number | Net | Basis/status | Notes

   One row per pin-to-net connection. Functional pin and net proposals are
   allowed while physical pin numbers remain `OPEN`. Treat a selected part's
   physical pin mapping as established only with manufacturer evidence
   (source, page or section, revision, date checked).
6. **Symbol-pin / manufacturer-package / footprint-pad review points.** What a
   reviewer must confirm before layout.
7. **Calculations and checks required.** What to calculate or check, with
   assumptions and limitations. Comparing or calculating against supplied,
   sourced ratings does not establish source authenticity or the correctness
   of the engineering model.
8. **Proposed KiCad schematic-entry and visual-review steps.** How a human
   should enter and visually review the unit. Do not create or edit KiCad
   files.
9. **Unit findings and pending tests.** Findings needing resolution and tests
   still pending for integration or prototype.
10. **Decision status and check results.** Record check-specific results,
    open findings, and any human approval together rather than collapsing
    them into one overall status. Use the blueprint statuses (`OPEN`,
    `BLOCKED`, `FINDING`, `PASS_WITH_EVIDENCE`, `NOT_ASSESSED`,
    `HUMAN_APPROVAL_REQUIRED`) for the affected items. One overall status must
    not hide unresolved blockers or imply manufacturing approval.

## Evidence classes

Label every connection, value, rating, MPN, footprint, and source as:

- **Supported** — backed by a supplied or accessible manufacturer source;
  record source, page or section, revision, and date checked.
- **Proposal** — an engineering proposal awaiting human review; not verified.
- **Unknown** — not established; mark `OPEN` or `BLOCKED`.

## Evidence and productive design behavior

- User-supplied requirements are attributed to the user. They are not
  measured or independently verified facts.
- Manufacturer pin numbers and ratings require the actual applicable source.
- Calculated values may be proposed using stated inputs, formulas, and
  assumptions. A proposal is not an approved design.
- Do not claim a source was checked if the agent could not access it.
- Missing information blocks the affected decision, not necessarily all
  useful work on the unit.
- Do not require the user to supply an MPN merely to prepare a functional
  concept or perform a calculation.

## Rules

- Do not invent datasheet content, citations, pin numbers, electrical values,
  MPNs, footprints, or sources.
- Where a pin, value, rating, MPN, footprint, or source cannot be established,
  mark it `OPEN` or `BLOCKED`. Do not guess.
- Treat reference designs as inputs to review, not as automatic proof of
  suitability for a different product.
- A netlist match checks consistency between representations. It does not
  prove that the original electrical design is correct.
- Critical pin mapping must be reviewed against manufacturer evidence.
- Symbol, pin, footprint, and exact MPN relationships must be reviewed.
- Do not approve manufacturing and do not claim regulatory compliance.
- Do not assume access to local KiCad or private documents.
- Do not create or modify schematic or PCB files.
- Keep the package proportional to complexity and risk.

## Review record

Record what was available to the agent, the sources used, and the open items,
following the evidence guidance in `docs/framework-blueprint.md`.
