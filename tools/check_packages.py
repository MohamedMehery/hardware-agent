#!/usr/bin/env python3
"""Check component package data consistency between a schematic BOM and a
PCB position file.

This is a DATA CONSISTENCY check only. A PASS means the exported files agree
with each other (references, footprints, MPN presence, and supplied
voltage/power numbers). It does NOT mean a footprint is correct for the
part, that pad geometry is right, or that safety spacing is adequate. Those
require the human review in .agents/skills/component-package-review/SKILL.md.

Inputs:
  --bom   Schematic BOM CSV from `kicad-cli sch export bom`.
  --pos   Optional PCB position CSV from `kicad-cli pcb export pos
          --format csv`. When omitted, PCB-side checks are NOT_ASSESSED.

KiCad 10 export column names (verified against the KiCad 10.0 CLI manual,
https://docs.kicad.org/10.0/en/cli/cli.html, and the KiCad source):

  BOM (`kicad-cli sch export bom`): the header is whatever --labels sets.
  Documented defaults are --fields "Reference,Value,Footprint,QUANTITY,DNP"
  with --labels "Refs,Value,Footprint,Qty,DNP", so a default export header
  is `Refs,Value,Footprint,Qty,DNP`. This repository's tools/export_bom.py
  overrides the labels to
  `Reference,Quantity,Value,Footprint,Manufacturer,MPN,Datasheet,DNP`.
  This checker accepts `Reference` or `Refs` for the reference column and
  `Quantity` or `Qty` for the quantity column; `Footprint` is required.

  Position (`kicad-cli pcb export pos --format csv`): the CSV header is
  fixed by KiCad as `Ref,Val,Package,PosX,PosY,Rot,Side` (see
  pcbnew/exporters/place_file_exporter.cpp in the KiCad source). `Package`
  is the footprint library item name only (no `Library:` prefix), and
  `Side` is `top` or `bottom`. `Ref` and `Package` are required here.

Because the BOM footprint is normally `Library:Item` while the position
`Package` is `Item` only, footprint comparison uses the item name after the
last `:` on the BOM side. A mismatch is reported only when the item names
differ.

Voltage/power columns are a project input contract, not KiCad columns:
`AppliedVoltage`/`VoltageRating` (volts) and `AppliedPower`/`PowerRating`
(watts), as plain decimal numbers (e.g. `12`, `0.5`). A comparison is made
only when BOTH columns of a pair are present in the BOM header AND both
values parse as numbers; otherwise that check is NOT_ASSESSED for the row.
Applied strictly greater than rating is a finding.

Grouped BOM rows are expanded: the reference cell may list several
references separated by commas (e.g. `R1, R2`), and simple ranges such as
`R1-R3` (KiCad's default --ref-range-delimiter) are expanded. Export the
BOM and the position file with matching DNP handling; this checker does
not filter DNP rows.

Status vocabulary:
  PASS       no findings in the checks that ran.
  FAIL       one or more findings (see report "findings").
  BLOCKED    an input file is missing/unreadable or a required column is
             absent; the checks did not complete.
  NOT_ASSESSED  a check could not run (no --pos given, or voltage/power
             fields not supplied). Listed in the report; it does not by
             itself change the exit code.

Exit codes: 0 PASS, 1 FAIL, 2 BLOCKED.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BOM = ROOT / "build" / "output" / "bom.csv"
REPORT_PATH = ROOT / "build" / "reports" / "package_check.json"

# KiCad 10 `sch export bom` documented default labels (CLI manual) and this
# repository's tools/export_bom.py labels. See module docstring.
BOM_REF_COLUMNS = ("Reference", "Refs")
BOM_QUANTITY_COLUMNS = ("Quantity", "Qty")
BOM_FOOTPRINT_COLUMN = "Footprint"
BOM_MPN_COLUMN = "MPN"

# KiCad 10 `pcb export pos --format csv` fixed header (KiCad source).
POS_REF_COLUMN = "Ref"
POS_PACKAGE_COLUMN = "Package"

# Project input contract for voltage/power comparison (not KiCad columns).
VOLTAGE_APPLIED_COLUMN = "AppliedVoltage"
VOLTAGE_RATING_COLUMN = "VoltageRating"
POWER_APPLIED_COLUMN = "AppliedPower"
POWER_RATING_COLUMN = "PowerRating"

_RANGE_RE = re.compile(r"^([A-Za-z]+)(\d+)-([A-Za-z]+)(\d+)$")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Check BOM/PCB package data consistency. Consistency only; "
            "not a footprint correctness or safety check."
        )
    )
    parser.add_argument(
        "--bom",
        default=str(DEFAULT_BOM),
        help="Path to schematic BOM CSV (default: build/output/bom.csv).",
    )
    parser.add_argument(
        "--pos",
        default=None,
        help=(
            "Optional path to PCB position CSV "
            "(`kicad-cli pcb export pos --format csv`). "
            "When omitted, PCB-side checks are NOT_ASSESSED."
        ),
    )
    parser.add_argument(
        "--report",
        default=None,
        help="Path for the JSON report (default: build/reports/package_check.json).",
    )
    return parser.parse_args(argv)


def read_csv(path):
    """Read a CSV file, returning (headers, rows). Raises OSError."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        rows = list(reader)
    return headers, rows


def pick_column(headers, candidates):
    """Return the first candidate present in headers, else None."""
    for candidate in candidates:
        if candidate in headers:
            return candidate
    return None


def expand_references(cell):
    """Expand a BOM reference cell into individual references.

    Splits on commas and expands simple ranges like `R1-R3` (KiCad's
    default --ref-range-delimiter). Tokens that do not match the range
    pattern are kept as-is.
    """
    refs = []
    for token in (cell or "").split(","):
        token = token.strip()
        if not token:
            continue
        match = _RANGE_RE.match(token)
        if match and match.group(1) == match.group(3):
            start = int(match.group(2))
            end = int(match.group(4))
            step = 1 if end >= start else -1
            for number in range(start, end + step, step):
                refs.append(f"{match.group(1)}{number}")
        else:
            refs.append(token)
    return refs


def footprint_item_name(footprint):
    """Return the item name of a `Library:Item` footprint (or the value)."""
    return (footprint or "").strip().rsplit(":", 1)[-1].strip()


def parse_number(text):
    """Parse a plain decimal number; return None when not parseable."""
    try:
        return float((text or "").strip())
    except ValueError:
        return None


def write_report(report, report_path):
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def base_report(scope_note):
    return {
        "status": "BLOCKED",
        "scope": (
            "Data consistency between exported BOM and position files only. "
            "A PASS does not mean a footprint is correct for the part, that "
            "pad geometry is right, or that safety spacing is adequate. "
            + scope_note
        ),
        "findings": [],
        "not_assessed": [],
    }


def main(argv=None):
    args = parse_args(argv)
    report_path = Path(args.report) if args.report else REPORT_PATH

    # --- Load BOM -------------------------------------------------------
    bom_path = Path(args.bom)
    if not bom_path.is_file():
        report = base_report("BOM file not found.")
        report["reason"] = f"BOM file not found: {bom_path}"
        write_report(report, report_path)
        print(f"ERROR: BOM file not found: {bom_path}", file=sys.stderr)
        return 2

    try:
        bom_headers, bom_rows = read_csv(bom_path)
    except OSError as error:
        report = base_report("BOM file could not be read.")
        report["reason"] = f"BOM file could not be read: {error}"
        write_report(report, report_path)
        print(f"ERROR: BOM file could not be read: {error}", file=sys.stderr)
        return 2

    ref_column = pick_column(bom_headers, BOM_REF_COLUMNS)
    quantity_column = pick_column(bom_headers, BOM_QUANTITY_COLUMNS)
    has_footprint_column = BOM_FOOTPRINT_COLUMN in bom_headers
    has_mpn_column = BOM_MPN_COLUMN in bom_headers

    if ref_column is None or not has_footprint_column:
        missing = []
        if ref_column is None:
            missing.append(
                "reference column (expected one of: "
                + ", ".join(BOM_REF_COLUMNS)
                + ")"
            )
        if not has_footprint_column:
            missing.append(f"{BOM_FOOTPRINT_COLUMN} column")
        report = base_report("Required BOM columns are missing.")
        report["reason"] = "Missing required BOM column(s): " + "; ".join(missing)
        report["bom_columns_found"] = bom_headers
        write_report(report, report_path)
        print(f"ERROR: {report['reason']}", file=sys.stderr)
        return 2

    # --- Expand BOM rows into per-reference records ---------------------
    findings = []
    not_assessed = []
    bom_refs = {}  # reference -> record dict

    voltage_columns_present = (
        VOLTAGE_APPLIED_COLUMN in bom_headers
        and VOLTAGE_RATING_COLUMN in bom_headers
    )
    power_columns_present = (
        POWER_APPLIED_COLUMN in bom_headers
        and POWER_RATING_COLUMN in bom_headers
    )

    for row_index, row in enumerate(bom_rows, start=1):
        refs = expand_references(row.get(ref_column))
        if not refs:
            findings.append(
                {
                    "code": "MISSING_REFERENCE",
                    "reference": None,
                    "detail": (
                        f"BOM row {row_index}: empty {ref_column} cell."
                    ),
                }
            )
            continue

        if quantity_column is not None:
            quantity = parse_number(row.get(quantity_column))
            if quantity is not None and int(quantity) != len(refs):
                findings.append(
                    {
                        "code": "QUANTITY_MISMATCH",
                        "reference": refs[0],
                        "detail": (
                            f"BOM row {row_index}: {quantity_column} is "
                            f"{row.get(quantity_column).strip()} but the "
                            f"reference cell lists {len(refs)} reference(s): "
                            + ", ".join(refs)
                        ),
                    }
                )

        footprint = (row.get(BOM_FOOTPRINT_COLUMN) or "").strip()
        mpn = (row.get(BOM_MPN_COLUMN) or "").strip() if has_mpn_column else ""

        for ref in refs:
            if ref in bom_refs:
                findings.append(
                    {
                        "code": "DUPLICATE_REFERENCE",
                        "reference": ref,
                        "detail": (
                            f"Reference {ref} appears more than once in the "
                            "BOM (row "
                            f"{row_index} duplicates an earlier row)."
                        ),
                    }
                )
                continue
            bom_refs[ref] = {
                "footprint": footprint,
                "mpn": mpn,
                "applied_voltage": row.get(VOLTAGE_APPLIED_COLUMN),
                "voltage_rating": row.get(VOLTAGE_RATING_COLUMN),
                "applied_power": row.get(POWER_APPLIED_COLUMN),
                "power_rating": row.get(POWER_RATING_COLUMN),
            }

            if not footprint:
                findings.append(
                    {
                        "code": "MISSING_FOOTPRINT",
                        "reference": ref,
                        "detail": f"Reference {ref}: empty Footprint.",
                    }
                )
            if not has_mpn_column:
                findings.append(
                    {
                        "code": "MISSING_MPN",
                        "reference": ref,
                        "detail": (
                            f"Reference {ref}: BOM export has no MPN column, "
                            "so no manufacturer part number is recorded."
                        ),
                    }
                )
            elif not mpn:
                findings.append(
                    {
                        "code": "MISSING_MPN",
                        "reference": ref,
                        "detail": f"Reference {ref}: empty MPN.",
                    }
                )

            # Voltage/power: compare only when both fields are supplied.
            for label, applied_key, rating_key, present, code in (
                (
                    "voltage",
                    "applied_voltage",
                    "voltage_rating",
                    voltage_columns_present,
                    "VOLTAGE_ABOVE_RATING",
                ),
                (
                    "power",
                    "applied_power",
                    "power_rating",
                    power_columns_present,
                    "POWER_ABOVE_RATING",
                ),
            ):
                if not present:
                    not_assessed.append(
                        {
                            "check": f"{label}_rating",
                            "reference": ref,
                            "detail": (
                                f"Reference {ref}: {label} comparison needs "
                                f"both the applied and rating columns in the "
                                "BOM; they are not both present."
                            ),
                        }
                    )
                    continue
                applied = parse_number(bom_refs[ref][applied_key])
                rating = parse_number(bom_refs[ref][rating_key])
                if applied is None or rating is None:
                    not_assessed.append(
                        {
                            "check": f"{label}_rating",
                            "reference": ref,
                            "detail": (
                                f"Reference {ref}: {label} comparison needs "
                                "both an applied and a rating value as plain "
                                "numbers; at least one is blank or not "
                                "parseable."
                            ),
                        }
                    )
                elif applied > rating:
                    findings.append(
                        {
                            "code": code,
                            "reference": ref,
                            "detail": (
                                f"Reference {ref}: applied {label} "
                                f"{applied:g} exceeds rating {rating:g}."
                            ),
                        }
                    )

    # --- Load position file (optional) ----------------------------------
    pos_refs = None  # None means "not supplied"
    if args.pos is not None:
        pos_path = Path(args.pos)
        if not pos_path.is_file():
            report = base_report("Position file not found.")
            report["reason"] = f"Position file not found: {pos_path}"
            report["bom_columns_found"] = bom_headers
            report["bom_references"] = sorted(bom_refs)
            report["findings"] = findings
            report["not_assessed"] = not_assessed
            write_report(report, report_path)
            print(f"ERROR: Position file not found: {pos_path}", file=sys.stderr)
            return 2

        try:
            pos_headers, pos_rows = read_csv(pos_path)
        except OSError as error:
            report = base_report("Position file could not be read.")
            report["reason"] = f"Position file could not be read: {error}"
            report["bom_columns_found"] = bom_headers
            report["bom_references"] = sorted(bom_refs)
            report["findings"] = findings
            report["not_assessed"] = not_assessed
            write_report(report, report_path)
            print(
                f"ERROR: Position file could not be read: {error}",
                file=sys.stderr,
            )
            return 2

        if POS_REF_COLUMN not in pos_headers or POS_PACKAGE_COLUMN not in pos_headers:
            missing = []
            if POS_REF_COLUMN not in pos_headers:
                missing.append(POS_REF_COLUMN)
            if POS_PACKAGE_COLUMN not in pos_headers:
                missing.append(POS_PACKAGE_COLUMN)
            report = base_report("Required position columns are missing.")
            report["reason"] = (
                "Missing required position column(s): " + ", ".join(missing)
                + " (expected KiCad `pcb export pos --format csv` header: "
                "Ref,Val,Package,PosX,PosY,Rot,Side)"
            )
            report["pos_columns_found"] = pos_headers
            report["bom_columns_found"] = bom_headers
            report["bom_references"] = sorted(bom_refs)
            report["findings"] = findings
            report["not_assessed"] = not_assessed
            write_report(report, report_path)
            print(f"ERROR: {report['reason']}", file=sys.stderr)
            return 2

        pos_refs = {}  # reference -> package
        for row_index, row in enumerate(pos_rows, start=1):
            ref = (row.get(POS_REF_COLUMN) or "").strip()
            if not ref:
                findings.append(
                    {
                        "code": "MISSING_REFERENCE",
                        "reference": None,
                        "detail": (
                            f"Position row {row_index}: empty Ref cell."
                        ),
                    }
                )
                continue
            if ref in pos_refs:
                findings.append(
                    {
                        "code": "DUPLICATE_REFERENCE",
                        "reference": ref,
                        "detail": (
                            f"Reference {ref} appears more than once in the "
                            "position file."
                        ),
                    }
                )
                continue
            pos_refs[ref] = (row.get(POS_PACKAGE_COLUMN) or "").strip()

        # --- Cross-check BOM against PCB --------------------------------
        for ref in sorted(bom_refs):
            if ref not in pos_refs:
                findings.append(
                    {
                        "code": "REF_ON_BOM_NOT_ON_PCB",
                        "reference": ref,
                        "detail": (
                            f"Reference {ref} is in the BOM but has no "
                            "position entry on the PCB."
                        ),
                    }
                )
        for ref in sorted(pos_refs):
            if ref not in bom_refs:
                findings.append(
                    {
                        "code": "REF_ON_PCB_NOT_ON_BOM",
                        "reference": ref,
                        "detail": (
                            f"Reference {ref} is on the PCB but is not in "
                            "the BOM."
                        ),
                    }
                )
        for ref in sorted(set(bom_refs) & set(pos_refs)):
            bom_item = footprint_item_name(bom_refs[ref]["footprint"])
            pos_item = footprint_item_name(pos_refs[ref])
            if bom_item and pos_item and bom_item != pos_item:
                findings.append(
                    {
                        "code": "FOOTPRINT_MISMATCH",
                        "reference": ref,
                        "detail": (
                            f"Reference {ref}: BOM footprint "
                            f"'{bom_refs[ref]['footprint']}' (item "
                            f"'{bom_item}') does not match PCB package "
                            f"'{pos_refs[ref]}' (item '{pos_item}')."
                        ),
                    }
                )
    else:
        not_assessed.append(
            {
                "check": "pcb_cross_check",
                "reference": None,
                "detail": (
                    "No --pos position file supplied; reference presence "
                    "and footprint agreement between BOM and PCB were not "
                    "checked."
                ),
            }
        )

    # --- Report ----------------------------------------------------------
    status = "FAIL" if findings else "PASS"
    report = base_report("Checks that ran are listed in checks_run.")
    report.update(
        {
            "status": status,
            "bom_path": str(bom_path),
            "pos_path": str(args.pos) if args.pos else None,
            "bom_columns_found": bom_headers,
            "bom_references": sorted(bom_refs),
            "pos_references": sorted(pos_refs) if pos_refs is not None else None,
            "checks_run": [
                "missing_footprint",
                "missing_mpn",
                "duplicate_reference",
                "quantity_mismatch",
                "voltage_rating",
                "power_rating",
            ]
            + (
                ["pcb_cross_check"]
                if pos_refs is not None
                else []
            ),
            "findings_count": len(findings),
            "findings": findings,
            "not_assessed": not_assessed,
        }
    )
    write_report(report, report_path)

    print(f"Package check: {status}")
    print(f"  BOM references: {len(bom_refs)}")
    if pos_refs is not None:
        print(f"  PCB references: {len(pos_refs)}")
    print(f"  Findings: {len(findings)}")
    print(f"  Not assessed: {len(not_assessed)}")
    print(f"  Report: {report_path}")
    if status == "PASS":
        print(
            "  PASS means data consistency only; it does not mean a "
            "footprint is correct."
        )

    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
