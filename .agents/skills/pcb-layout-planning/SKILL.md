---
name: pcb-layout-planning
description: Plan PCB layer count, placement, and routing as a reviewable guidance package with visual-guidance prompts, without inventing dimensions, isolation distances, or fabrication limits.
---

# PCB Layout Planning

## When to use

Use this skill when asked to plan PCB layout: choose or compare layer counts,
produce a conceptual floorplan and placement priorities, or prepare staged
KiCad implementation and review steps. It produces a planning package, not a
PCB file, routing, or manufacturing output.

Do not use it for BOM review (use `.agents/skills/bom-review/SKILL.md`), to
prepare a circuit unit for schematic entry (use
`.agents/skills/circuit-unit-preparation/SKILL.md`), or to interpret ERC/DRC
reports (use `.agents/skills/kicad-verification/SKILL.md`).

## Scope and status boundaries

- This skill is documentation and planning only. Do not create or edit
  `.kicad_*` files, route tracks, generate Gerbers, or produce manufacturing
  outputs. A human performs KiCad implementation.
- Do not make a final layer-count decision for a specific product. Layer-count
  comparisons end in a proposal marked `HUMAN_APPROVAL_REQUIRED`.
- Do not invent track widths, clearances, creepage or clearance distances,
  impedance targets, or fabrication limits. Where a value is not sourced,
  mark it `OPEN`.
- Do not claim that a clean DRC proves safety, manufacturability, or
  compliance. See `docs/framework-blueprint.md` and `AGENTS.md`.
- Implemented in this repository: `tools/run_checks.py` (local ERC/DRC),
  `tools/export_bom.py`, `tools/validate_bom.py`. Not implemented: any
  manufacturing-file exporter, MCP integration, CAD editing backend, or
  renderer. Do not claim these exist.

## 1. Identify inputs and blockers

For each planning stage, list what is available and what is missing. Check, as
applicable:

- Schematic/netlist revision and component footprints (exact MPNs and
  footprint mappings where known; otherwise `OPEN`).
- Board outline, mounting holes, connectors, enclosure constraints, and
  keepouts (rule areas in KiCad).
- Voltages, currents, signal constraints (speed, differential pairs, sensitive
  or analog circuits), and any approved requirements.
- Fabrication capabilities and possible stackups. Note that
  `rules/fabrication-profile.yaml` is currently `NOT_CONFIGURED`; do not
  treat it as a source of limits.
- Isolation boundaries and approved isolation requirements.
- Manufacturer layout guidance and reference designs, with source, page or
  section, revision, and date checked.

Unknown inputs may still permit a conceptual floorplan. Mark each missing
input `OPEN` (work can be defined but not concluded) or `BLOCKED` (work
cannot proceed until a named dependency is resolved), per the status
vocabulary in `docs/framework-blueprint.md`. Missing information blocks the
affected decision, not necessarily all useful planning.

## 2. Layer-count decision

Compare up to two relevant layer-count/stackup candidates. For each, explain
the expected trade-offs using available evidence:

- Routing: number of signal layers, via count, escape routing for dense
  packages.
- Return paths: availability of solid reference planes and plane continuity.
- Fabrication: stackup availability from the chosen fabricator, cost, and
  lead time.
- Risk: what could go wrong (e.g. no plane for a sensitive net, unroutable
  areas) and how it would be detected.

Do not assume fewer layers are always easier, and do not assume four layers
automatically solve EMC or isolation. If evidence is insufficient, say so and
keep the comparison `OPEN`. Record the selection as a proposal for human
review (`HUMAN_APPROVAL_REQUIRED`); the agent does not decide.

## 3. Practical layout guidance package

Produce a concise package with these sections:

1. **Functional floorplan and placement priorities.** Group components by
   function; place connectors, power, and sensitive circuits first; note
   thermal and mechanical constraints where known.
2. **Placement table.** One row per placed item:

       Ref | Footprint | X | Y | Rotation | Side | Status | Rationale

   Status is `FIXED` (constrained by mechanics or an approved requirement),
   `PROPOSED` (a suggestion awaiting review), or `UNKNOWN` (`OPEN`).
3. **Routing priorities, allowed layers, and open constraints.** Set the
   routing order and allowed layers from the specific board's constraints,
   rather than assuming a universal order. Record the rationale and
   unresolved rules. Iterate placement and routing when findings require it,
   and re-review the affected steps.
4. **Return-path, copper-zone, and isolation review points.** Where return
   paths need checking, which zones are planned and their net/priority, and
   where isolation boundaries must be respected. Do not state isolation
   distances without an approved source.
5. **Staged KiCad implementation and review steps.** Concrete steps a human
   can follow in KiCad (see section 6).
6. **Findings, missing information, and pending human decisions.** Every gap
   marked `OPEN` or `BLOCKED`, with the decision needed.

If coordinates are proposed, record units, origin, X/Y axis directions,
rotation convention, board side, view direction, and the board revision.
State whether a bottom-side view is mirrored. Proposed coordinates are
planning aids; they have not been applied in KiCad.

## 4. Visual guidance and image prompts

A conceptual floorplan may be generated from a description, but must be
labeled CONCEPT ONLY — NOT TO SCALE. A generative image is an explanatory
aid, not authoritative PCB geometry or proof of connectivity, DRC,
safety, or compliance.

For precise per-layer review, use an export from the actual CAD revision
or a deterministic rendering of checked layout data. If neither exists,
mark the precise review BLOCKED. Retain the original export for comparison;
do not assume an image model preserves its geometry. Record revision,
layer, orientation, scale, and view direction when available; mark
missing information OPEN.

Keep prompt templates short and practical. Mark unknown inputs `OPEN` in the
prompt rather than filling them in.

**Conceptual functional floorplan:**

    Conceptual PCB floorplan diagram, top view, board revision OPEN, outline
    OPEN, functional blocks: [list blocks], connectors at [edges, OPEN],
    not to scale, no electrical claims.

**Placement review:**

    PCB placement review diagram, top view, revision OPEN, components shown
    as labelled rectangles by reference designator, fixed items marked FIXED,
    proposed items marked PROPOSED, unknown positions marked OPEN, not to
    scale.

**Per-layer review of one shared layout:**

    Using the supplied CAD-derived layer view for revision [REVISION],
    layer [LAYER], orientation [VIEW], add callouts for [REVIEW POINTS].
    Preserve the original separately for comparison. Do not add or
    change tracks, pads, vias, nets, or dimensions. Missing input: OPEN.
    Label: REVIEW AID — NOT MANUFACTURING DATA.

**Annotated review overlay:**

    Annotated PCB review overlay on the shared layout, revision OPEN, callouts
    for [review points], each callout labelled PROPOSED or OPEN, no
    connectivity or compliance claims.

## 5. Reference designs and KiCad

Adapt manufacturer reference layouts as inputs to review, not as automatic
proof of suitability for a different product. Check: same or compatible
footprints and pinouts, same operating conditions and component values,
applicable layout notes in the datasheet, and any differences in board
outline, connectors, or enclosure. Record what was copied, what was changed,
and what remains unverified.

Official KiCad documentation (KiCad 10.0) relevant to this skill:

- Board setup and stackup: https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#board-setup-stackup
- Plotting per-layer outputs (Gerber, SVG, PDF, DXF):
  https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#plotting
- Reference images on the board:
  https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#pcb-reference-images
- Rule areas and keepouts:
  https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#pcb-rule-areas
- Copper zones: https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#working-with-zones
- Design rules checking: https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#design-rule-checking
- Multichannel (repeated-channel) layout, PCB Editor manual:
  https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html
- KiCad CLI manual: https://docs.kicad.org/10.0/en/cli/cli.html

Distinguish documented KiCad capabilities from what this repository has
integrated or tested. In this repository, only `tools/run_checks.py`
(ERC/DRC), BOM export, and structural BOM validation are implemented; per-layer
plotting, reference-image workflows, and multichannel layout are documented
KiCad features that have not been integrated or tested here. Note the known
limitation in `AGENTS.md`: the current DRC runner does not explicitly request
zone refill, so DRC on a populated board with copper zones must not be
trusted until the local operator verifies the KiCad 10.0.9 behavior and the
runner is updated and tested.

## 6. Review boundaries

Describe staged review, in order:

1. **Placement** — footprints, orientation, keepouts, connector positions.
2. **Critical routing** — power, high-current, high-speed, differential, and
   sensitive nets; return paths.
3. **Remaining routing** — all other nets.
4. **Zone fill and DRC** — refill zones, then run DRC; record the rule
   profile used.
5. **Engineering and fabrication review** — human review against
   requirements, fabrication limits, and the release checklist
   (`docs/manufacturing-release-checklist.md`).

Record ignored checks, exclusions, unresolved findings, and human decisions
explicitly. A clean DRC means only that the named checks reported no
violations; it does not prove product safety or manufacturability.

## Review record

Record what was available to the agent, the sources used, and the open items,
following the evidence guidance in `docs/framework-blueprint.md`. Use the
blueprint statuses (`OPEN`, `BLOCKED`, `FINDING`, `PASS_WITH_EVIDENCE`,
`NOT_ASSESSED`, `HUMAN_APPROVAL_REQUIRED`) for the affected items; one
overall status must not hide unresolved blockers.
