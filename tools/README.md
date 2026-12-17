# Local tools

These tools are deterministic local helpers. They are not regulatory
compliance certification tools.

Use `python` on this machine. The `py -3` launcher currently points to a
missing interpreter.

## KiCad ERC/DRC checks

    python tools/run_checks.py

Optional explicit project and report directory:

    python tools/run_checks.py --project <path-to-project.kicad_pro> --report-dir <directory>

Typical exit codes:

- `0`: both ERC and DRC reported `NO_REPORTED_VIOLATIONS`.
- `1`: review required. Inspect `check_summary.json`, the raw JSON reports,
  and the local `.log` files.
- `2`: setup or project-discovery failure; the checks did not complete
  normally.

A clean ERC/DRC result on the current smoke-test board does not validate a
real circuit and does not prove safety, manufacturability, or regulatory
compliance.

## BOM export

Review export, retaining DNP rows:

    python tools/export_bom.py --mode review

Release-mode export excludes DNP rows and therefore requires a variant:

    python tools/export_bom.py --mode release --variant <variant-name>

Important limits:

- Export success only means KiCad wrote a CSV from schematic fields.
- A headers-only BOM from an empty schematic is not a reviewed BOM.
- Release mode is not, by itself, manufacturing approval.
- Manufacturing-file generation has not been implemented as an approved
  automated release workflow yet.

## BOM structural validation

    python tools/validate_bom.py

BOM validation statuses in `build/reports/bom_validation.json`:

- `PASS`: required columns exist and populated rows have required fields.
- `FAIL`: required structural problems were found.
- `BLOCKED`: BOM file is missing or has no data rows.

This validator does **not** verify that an MPN exists, that a part is in
stock, that ratings are suitable, that a footprint matches the package, or
that RoHS/REACH or any other regulatory claim is true. Duplicate-reference
and numeric-quantity validation are also not implemented yet.

## Repository tests

    python -m unittest discover -s tests -p "test_*.py" -v

The invalid-outline fixture is intentionally invalid and must not be
repaired. A passing repository test means the tooling detected that fixture
as expected; it is not hardware or regulatory approval.
