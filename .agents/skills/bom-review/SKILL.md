---
name: bom-review
description: Review a schematic-derived BOM for export integrity, field completeness, part suitability, and sourcing evidence without claiming that export proves correctness.
---

# BOM Review

## When to use
Use this skill when preparing or reviewing a KiCad schematic BOM. If the schematic has no real component design or the product requirements are unknown, report `BLOCKED` or `NOT_ASSESSED`; do not invent parts or values.

## Required inputs
- Current schematic and project revision
- Product requirements and assumptions
- Intended assembly variant
- Review BOM exported from KiCad
- `docs/bom-policy.md`
- Manufacturer source material for selected parts

## Review workflow

### 1. Establish export scope
Record the project revision, variant, KiCad version, export settings, and date. Use the KiCad Symbol Fields Table for human preview and a generated BOM file for structured checks.

KiCad 10's `kicad-cli sch export bom` exports schematic fields; it does not establish that those fields are true. Consult the KiCad 10 CLI and schematic manuals before changing export settings:
- https://docs.kicad.org/10.0/en/cli/cli.html
- https://docs.kicad.org/10.0/en/eeschema/eeschema.html

### 2. Review population and exclusions
Distinguish populated, DNP, variant-specific, and excluded items. Do not filter DNP from a review export whose purpose is to inspect DNP decisions. Symbols marked `Exclude from BOM` may not appear in the export; review and record them separately. Do not rely on the deprecated KiCad 10 `--include-excluded-from-bom` option.

### 3. Check file and field integrity
Check references, quantities, values, footprints, grouping, required fields, and reconciliation against the schematic. Required fields depend on item class and project policy. Record explicit exceptions; do not silently accept blanks or `TBD`.

### 4. Verify each purchasable part
For every assembly item, compare the exact MPN against an authoritative manufacturer source. Review package, pinout, footprint mapping, relevant electrical ratings, and any constraints in the requirements. Do not treat a similar part number or family datasheet as proof for the exact orderable part.

Record source URL, document/revision if available, date checked, reviewer, and unresolved questions. Stock and lifecycle claims must be dated. Material or regulatory claims need appropriate evidence; do not infer them from a field value.

### 5. Keep findings separate
Report these dimensions separately:
- `EXPORT_INTEGRITY`
- `FIELD_COMPLETENESS`
- `PART_TECHNICAL_REVIEW`
- `SUPPLY_AND_LIFECYCLE_REVIEW`
- `MATERIAL_EVIDENCE_REVIEW`
- `HUMAN_RELEASE_REVIEW`

Use `PASS`, `FAIL`, `BLOCKED`, or `NOT_ASSESSED` per dimension. A successful CSV export is not a pass for part correctness. The agent may summarize evidence and blockers but must not provide final human release approval.

## Output
Provide:
1. Project revision and variant reviewed
2. Export file and date
3. Status for each review dimension
4. Missing or conflicting fields
5. Part-specific evidence URLs and dates
6. Open blockers and exactly what must happen next

Never claim that a BOM is fully verified or that the product is CE/FCC/UL/RoHS/IPC compliant based only on this review.
