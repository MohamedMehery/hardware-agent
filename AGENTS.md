# AGENTS.md — Hardware Agent Workspace

## Project status
- This repository is currently local-only. Do not assume a cloud agent can access it or the local KiCad installation.
- Local environment: Windows, KiCad CLI 10.0.9.
- `python` works in this environment. The `py -3` launcher currently points to a missing interpreter; use `python`.
- The KiCad project is under `hardware/project/` and uses the `board` basename.
- At the last reported check, this was a smoke-test project, not a populated production design. A clean ERC/DRC result on it does not validate a real circuit or product.
- `tests/fixtures/invalid-outline/` is an intentionally invalid test fixture. Do not modify or repair it.
- `tools/run_checks.py` is the only implemented KiCad project check (ERC/DRC).
- BOM export (`tools/export_bom.py`) and structural BOM validation (`tools/validate_bom.py`) are implemented. Manufacturing export and MCP integration are not implemented yet. One invalid-outline integration test exists.

## Agent access and file safety
- The local operator runs KiCad and local commands.
- Do not claim that a local check ran unless a fresh report from that run is available.
- Do not directly create or edit `.kicad_*` files. Propose changes in documentation until a KiCad editing method has been tested and approved for this repository.
- Do not edit generated reports by hand.
- Do not generate manufacturing files until the release workflow and project-specific fabrication requirements have been reviewed.
- Do not assume Arena automatically discovers `.agents/skills/`; when using Arena, explicitly ask it to read this file and the relevant skill.

## Repository guide
- `hardware/project/` — KiCad project files.
- `docs/requirements.md` — product requirements; currently a template.
- `docs/assumptions.md` — assumptions and open questions.
- `docs/manufacturing-release-checklist.md` — release checklist.
- `docs/bom-policy.md` — BOM review policy.
- `docs/bom-review-checklist.md` — BOM review checklist.
- `docs/framework-blueprint.md` — intended workflow, verification levels, and schematic-authoring options.
- `docs/roadmap.md` — milestone plan with prerequisites and acceptance outcomes.
- `compliance/bom-review-register.csv` — BOM review register.
- `compliance/product-profile.yaml` — product and market profile; currently not assessed.
- `compliance/` — traceability, risks, and evidence records.
- `rules/fabrication-profile.yaml` — fabrication limits; currently not configured.
- `tools/run_checks.py` — local ERC/DRC runner.
- `tools/export_bom.py` — KiCad BOM export (review and release modes).
- `tools/validate_bom.py` — structural BOM validation.
- `build/reports/` — generated JSON reports and logs; both are git-ignored (only `.gitkeep` is tracked).
- `build/output/` — git-ignored output directory. `tools/export_bom.py` writes `bom.csv` here. No manufacturing-file exporter is implemented.
- `.agents/skills/` — repository skills for compatible agents such as Codex.
- `.agents/skills/circuit-unit-preparation/SKILL.md` — use when preparing one functional circuit unit as a review package for manual schematic entry.
- `.agents/skills/pcb-layout-planning/SKILL.md` — use when planning PCB layer count, placement, and routing as a reviewable guidance package with visual-guidance prompts.
- `.agents/skills/component-package-review/SKILL.md` — use when reviewing component package/footprint consistency (exact MPN → datasheet package drawing → symbol pins → footprint pads → PCB → BOM) with `tools/check_packages.py`; a checker pass means data consistency only, not a correct footprint.

## Requirements before design
Before proposing a circuit or choosing components, identify the intended function, interfaces, power conditions, mechanical constraints, production context, target markets, and whether radio or mains voltage is involved. Record unknowns in `docs/requirements.md` and `docs/assumptions.md`. Do not invent missing requirements.

## KiCad verification
Run local checks with:

    python tools/run_checks.py

Interpret the current script as follows:
- Exit 0: both checks returned `NO_REPORTED_VIOLATIONS`.
- Exit 1: review is required. Inspect each check status and JSON report; this can mean violations, a report error, or a KiCad CLI error.
- Exit 2: argument error or an exception during setup or checks. The run did not complete; an earlier check or old reports may still exist.

KiCad CLI returned exit code 5 in the observed invalid-outline test with `--exit-code-violations`; inspect the status and report rather than interpreting an exit code alone.

Reports are only current if the checks were run after the latest project edit. A clean result means only that these checks reported no violations; it does not prove circuit correctness, safety, manufacturability, or regulatory compliance.

The current `run_checks.py` DRC command does not explicitly request zone refill. Before relying on it for a populated PCB with copper zones, inspect the installed KiCad 10.0.9 DRC help, update the runner if required, and test the changed behavior.

## BOM review policy
- KiCad BOM export is sourced from schematic symbol fields. Exporting a CSV does not verify an MPN, datasheet, footprint, electrical suitability, lifecycle, stock, or regulatory evidence.
- Do not claim that a BOM is reviewed merely because it exported successfully.
- Keep BOM stages distinct: `NOT_STARTED`, `EXPORTED`, `STRUCTURALLY_REVIEWED`, `PARTS_TECHNICALLY_REVIEWED`, `EVIDENCE_REVIEWED`, and `RELEASE_REVIEW_REQUIRED`.
- Use a review BOM to inspect DNP status. Do not exclude DNP items from an export whose purpose is to review them.
- A release BOM must name the approved project revision and variant and follow the documented DNP policy.
- Symbols marked `Exclude from BOM` may not appear in the BOM export; audit those exclusions separately.
- For each purchasable assembly item, verify the exact manufacturer part number against an authoritative manufacturer source. Check package, pinout, footprint mapping, and relevant ratings. Record source URLs and the date checked.
- A blank or unknown required part field is an open issue, not an invitation to guess. Non-purchasable or intentionally unpopulated items need an explicit classification and rationale.
- Supply, lifecycle, RoHS, or REACH claims require dated evidence where applicable. Do not infer them from a populated field or an LLM response.
- Final release approval requires human review.

## Standards and regulatory claims
- Determine product and market applicability before citing a standard or directive.
- Verify the applicable edition and source for the actual product; do not treat a generic list of standards as automatically applicable.
- Never invent clearance, creepage, impedance, trace-width, or safety values.
- Never claim CE, FCC, UL, RoHS, or IPC compliance based only on ERC/DRC, a BOM export, or an agent review.
- Do not reproduce copyrighted standards text. Record identifiers, applicable clauses, source, and project-specific rationale.

## Not implemented
Do not call or claim the existence of:
- `tools/export_manufacturing.py`
- a BOM compliance or supply-chain verification script (export and structural validation ARE implemented)
- additional automated fixture tests beyond the invalid-outline case
- an MCP server connection

## Known intermittent KiCad CLI failure and report visibility

Observed locally on 2026-12-17 with KiCad 10.0.9 on Windows:
`kicad-cli sch erc` intermittently exited with code `4294967295` without
creating the expected JSON report. Logs have shown `std::bad_alloc` and one
`error 1450` failure while loading `_cvpcb.dll`. The root cause has not been
established. Do not attribute it definitively to the schematic, a file lock,
or system memory without fresh evidence.

Treat `REPORT_ERROR` with no valid JSON report as a tool/environment
failure, not as an ERC design violation. Do not edit the circuit to make
this failure disappear. Ask the local operator to retry after closing KiCad
GUI and unnecessary memory-heavy applications, preferably using a fresh
`--report-dir` under `%TEMP%`. If the failure persists, record the manual
GUI ERC result, date, KiCad version, and reviewer in
`docs/verification-notes.md`.

Generated reports and logs are git-ignored and may contain local paths.
For a remote review, commit a reviewed evidence record under
`compliance/evidence/reviews/` or record the outcome in
`docs/verification-notes.md`. Do not use `git add -f` for ignored reports
or logs. If no such evidence exists, the remote verification status is
`NOT_ASSESSED`.
