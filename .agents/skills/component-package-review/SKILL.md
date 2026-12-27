---
name: component-package-review
description: Review component package and footprint consistency from exact MPN through datasheet package drawing, symbol pins, footprint pads, PCB, and BOM, including voltage, power, and creepage review points with calculations shown.
---

# Component Package Review

## When to use
Use this skill when reviewing whether the footprint assigned to a component actually matches the physical package of the exact part being bought. If the exact MPN, the datasheet, or the project requirements are unknown, report `OPEN` or `NOT_ASSESSED` for the affected link; do not guess a package, pinout, or spacing value.

## Required inputs
- Exact manufacturer part number (MPN) per component, from the BOM
- Manufacturer datasheet for that exact MPN (package drawing section)
- KiCad schematic (symbol, pin numbers, assigned footprint)
- KiCad PCB (footprint pads, placement, rotation, side)
- Review BOM exported from KiCad (`tools/export_bom.py --mode review`)
- PCB position file, when available (`kicad-cli pcb export pos --format csv`)
- `docs/bom-policy.md` and the product requirements for voltage, power, and safety spacing
- `tools/check_packages.py` output, when run

## Review workflow

### 1. Trace each component through the full chain
For every component, walk this chain in order and record evidence at each link. A link that cannot be verified is `OPEN`, not assumed.

1. **Exact MPN** — read the MPN from the BOM. Confirm it is the exact orderable part, not a family or similar part number. Record the manufacturer source URL and the date checked.
2. **Datasheet package drawing** — from the datasheet for that exact MPN, record: package body size, pin count, pin pitch, pin 1 / orientation marker, thermal pad (if any), and the manufacturer's recommended land pattern or footprint. Record the datasheet document and revision.
3. **Symbol pins** — compare the KiCad symbol's pin numbers and pin names against the datasheet pinout. Check pin 1 orientation and any pin functions that depend on orientation (e.g. polarized parts, pin-1-marked ICs).
4. **Footprint pads** — compare the KiCad footprint against the datasheet drawing: pad count, pad pitch, pad size and shape, drill size (through-hole), thermal pad size and position, courtyard, footprint origin, and pin 1 marker. A footprint whose name merely resembles the package (e.g. `R_0603` for a part whose datasheet package differs) is not evidence.
5. **PCB** — check placement, rotation, and side against the footprint and the pin 1 marker; confirm the footprint on the PCB is the footprint reviewed in step 4, and that ERC/DRC results are current for the reviewed revision.
6. **BOM** — confirm the BOM row carries the same MPN, footprint, quantity, and DNP/variant decision as the schematic and PCB. Export the BOM and the position file with matching DNP handling; mismatched DNP filters produce false reference mismatches.

### 2. Run the consistency checker
Run the deterministic checker and attach its report:

    python tools/check_packages.py --bom build/output/bom.csv --pos <position.csv>

It reports missing footprint or MPN, references present on only one side, footprint mismatch between schematic and PCB, and applied voltage/power above rating when both fields are supplied (otherwise `NOT_ASSESSED`). A checker `PASS` means **data consistency only** — the exported files agree with each other. It does **not** mean the footprint is correct for the part, that pad geometry matches the datasheet, or that safety spacing is adequate. Those need the human review in this skill.

### 3. Voltage review points (show the calculation)
For each component, record the applied voltage and the rating from the datasheet, then show:

- `voltage margin = rating − applied`
- `voltage utilization = applied / rating × 100%`

Applied above rating is a finding. If either the applied value or the rating is unknown, the voltage check is `NOT_ASSESSED` — do not substitute a typical or nominal value.

### 4. Power review points (show the calculation)
For each component, record the applied power and the rating from the datasheet, then show:

- `power margin = rating − applied`
- `power utilization = applied / rating × 100%`
- Where the applied power is derived, show the derivation, e.g. `P = V × I`, `P = I² × R`, or `P = V² / R`, with the values used.

Applied above rating is a finding. If either value is unknown, the power check is `NOT_ASSESSED`. Note any derating rule from the requirements and show the derated limit in the calculation.

### 5. Creepage and clearance review points (show the calculation)
Creepage (along the surface) and clearance (through air) depend on the applicable standard for the actual product, the working voltage, pollution degree, and material group. Do not invent required values.

- Identify the applicable standard and edition for the product, and record the clause used. If the standard or the required spacing is unknown, the creepage/clearance check is `NOT_ASSESSED` (or `OPEN` if it blocks release).
- Measure the actual spacing on the PCB between the relevant conductors/pads (copper-to-copper, including pads of the reviewed footprint).
- Show: `spacing margin = actual − required`, for both creepage and clearance, with the measured and required values and their sources.

### 6. Human review required
Pad geometry and safety spacing need human review. The agent may compare the footprint against the datasheet drawing and summarize the measurements, but must not approve pad geometry, creepage, or clearance. Record the human reviewer, the date, and the revision reviewed.

## Output
Provide, per component:

1. Reference(s) and exact MPN, with manufacturer source URL and date checked
2. Datasheet document/revision and the package-drawing values used
3. Status per chain link: MPN → datasheet package drawing → symbol pins → footprint pads → PCB → BOM, each `PASS`, `FAIL`, `OPEN`, or `NOT_ASSESSED`
4. Voltage calculation: applied, rating, margin, utilization (or `NOT_ASSESSED`)
5. Power calculation: applied, rating, margin, utilization, derivation (or `NOT_ASSESSED`)
6. Creepage/clearance calculation: actual, required, margin, standard and clause (or `NOT_ASSESSED`)
7. Checker report status and findings, with the explicit note that a pass means data consistency only, not a correct footprint
8. Open blockers and exactly what must happen next, including the required human review of pad geometry and safety spacing

Never claim that a footprint is correct, or that the product is safe or compliant, based only on this review or on a checker pass.
