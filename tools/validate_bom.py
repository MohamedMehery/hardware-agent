#!/usr/bin/env python3
"""Validate exported BOM for structural completeness.

Checks DATA PRESENCE and CONSISTENCY only. Does NOT verify that a part
number is real, in stock, electrically suitable, or regulatory-compliant.
Those require engineering review per docs/bom-policy.md.

Status vocabulary:
  PASS    — all required fields populated, at least one data row.
  FAIL    — missing required fields or internal inconsistencies.
  BLOCKED — no data rows (empty schematic) or BOM file missing.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BOM = ROOT / "build" / "output" / "bom.csv"
REPORT_PATH = ROOT / "build" / "reports" / "bom_validation.json"

REQUIRED_COLUMNS = ["Reference", "Quantity", "Value", "Footprint"]
REVIEW_COLUMNS = ["Manufacturer", "MPN", "Datasheet"]
ALL_EXPECTED = REQUIRED_COLUMNS + REVIEW_COLUMNS + ["DNP"]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate BOM structure. Not a compliance tool."
    )
    parser.add_argument(
        "--bom",
        default=str(DEFAULT_BOM),
        help="Path to BOM CSV (default: build/output/bom.csv).",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    bom_path = Path(args.bom)

    if not bom_path.is_file():
        print(
            f"ERROR: BOM not found at {bom_path}. "
            "Run tools/export_bom.py first.",
            file=sys.stderr,
        )
        report = {
            "status": "BLOCKED",
            "reason": "BOM file not found",
            "scope": "Structural check only; not compliance verification.",
        }
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(
            json.dumps(report, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return 2

    with open(bom_path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        rows = list(reader)

    errors = []
    warnings = []

    # 1. Column presence
    for col in REQUIRED_COLUMNS:
        if col not in headers:
            errors.append(f"Missing required column: {col}")
    for col in REVIEW_COLUMNS:
        if col not in headers:
            warnings.append(f"Missing review column: {col}")

    # 2. Empty schematic guard
    if len(rows) == 0:
        status = "BLOCKED"
        errors.append(
            "BOM has headers only — no components in schematic. "
            "Populate the design before release."
        )
    else:
        # 3. Per-row checks
        for idx, row in enumerate(rows, start=1):
            ref = (row.get("Reference") or f"row-{idx}").strip()
            for col in REQUIRED_COLUMNS:
                if col in headers and not (row.get(col) or "").strip():
                    errors.append(f"Row {idx} ({ref}): empty {col}")
            for col in REVIEW_COLUMNS:
                if col in headers and not (row.get(col) or "").strip():
                    warnings.append(f"Row {idx} ({ref}): empty {col}")

        status = "FAIL" if errors else "PASS"

    report = {
        "status": status,
        "scope": (
            "Field completeness and consistency only. Does NOT verify "
            "part authenticity, availability, ratings, or compliance."
        ),
        "total_rows": len(rows),
        "columns_found": headers,
        "errors_count": len(errors),
        "warnings_count": len(warnings),
        "errors": errors[:100],
        "warnings": warnings[:100],
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"BOM Validation: {status}")
    print(f"  Rows: {len(rows)}")
    print(f"  Errors: {len(errors)}")
    print(f"  Warnings: {len(warnings)}")
    print(f"  Report: {REPORT_PATH.relative_to(ROOT).as_posix()}")

    if status == "BLOCKED":
        return 2
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
