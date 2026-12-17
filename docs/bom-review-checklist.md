# BOM Review Checklist

## A. Scope and export
- [ ] KiCad project revision and schematic revision are recorded.
- [ ] The intended assembly variant is identified.
- [ ] The review BOM was generated from the schematic and the export settings are recorded.
- [ ] The Symbol Fields Table was inspected before export.
- [ ] DNP items and `Exclude from BOM` symbols were handled according to the BOM policy.
- [ ] The exported file is treated as generated output, not edited as the source of truth.

## B. Structural checks
- [ ] Every included row has valid reference(s) and quantity.
- [ ] Grouping combines only items that are genuinely interchangeable for this assembly.
- [ ] Required project fields are populated for each purchasable assembly item.
- [ ] Missing, duplicate, ambiguous, or `TBD` entries are recorded as open issues.
- [ ] BOM rows reconcile to the intended schematic population and variant.

## C. Part and footprint review
- [ ] Exact MPN is checked against a manufacturer source.
- [ ] Package, pinout, and relevant footprint dimensions match the selected part.
- [ ] Relevant electrical, thermal, and environmental ratings satisfy documented requirements.
- [ ] Alternatives are explicitly approved and are not silently grouped with the primary MPN.

## D. Sourcing and evidence
- [ ] Availability or lifecycle statements cite a source and date checked.
- [ ] RoHS, REACH, or other material evidence is recorded when applicable.
- [ ] Datasheet/product-page URLs and evidence paths are recorded.
- [ ] Copyrighted third-party documents are not copied into the repository without permission.

## E. Review decision
- [ ] Open questions and exceptions have owners and dispositions.
- [ ] A human reviewer recorded name, date, revision, and decision.
- [ ] BOM export success has not been mistaken for technical verification or regulatory approval.
