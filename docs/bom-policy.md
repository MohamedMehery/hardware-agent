# BOM Policy

Status: DRAFT. No production BOM exists yet.

## Purpose
Define how the project will preview, export, inspect, and approve a BOM. A successful export is not proof that the parts or their data are correct.

## BOM stages
1. Review BOM: inspect the schematic fields and exported rows, including DNP status where present.
2. Structural review: check references, quantities, required fields, grouping, project revision, and variant.
3. Technical part review: verify exact MPN, package, pinout, footprint mapping, and relevant ratings against authoritative manufacturer information.
4. Evidence review: record source URLs, dates, and applicable supplier or material declarations.
5. Release review: a human reviewer approves the named revision and variant.

## Export behavior
KiCad 10 provides `kicad-cli sch export bom`. Use the installed CLI help before implementing a project script. The KiCad Symbol Fields Table is the human preview point; the exported file reflects the fields and settings selected there.

For a review export, retain DNP information rather than filtering DNP items out. For a release export, use the approved variant and the documented DNP policy.

Symbols marked `Exclude from BOM` are not a substitute for a visible BOM row. Record and review those exclusions separately. Do not rely on KiCad 10's deprecated `--include-excluded-from-bom` option to restore them.

## Minimum information to review
For each purchasable assembly item, review as applicable:
- Reference(s) and quantity
- Value or functional description
- Assigned footprint
- Manufacturer and exact orderable MPN
- Manufacturer datasheet or product-page URL
- Package and pinout match
- Relevant electrical and environmental ratings
- Variant and DNP/population decision
- Evidence source and date checked
- Reviewer, status, and notes

A non-purchasable, generic, DNP, or excluded item must have an explicit classification and rationale. Do not silently treat missing MPN data as verified.

## Validation boundaries
A future deterministic validator may check file structure, duplicate references, missing required fields, and policy consistency. It cannot prove electrical suitability, manufacturer authenticity, current stock, or regulatory compliance. Those require evidence and engineering review.

## References
- KiCad 10 CLI manual: https://docs.kicad.org/10.0/en/cli/cli.html
- KiCad 10 Schematic Editor manual: https://docs.kicad.org/10.0/en/eeschema/eeschema.html
