#!/usr/bin/env python3
"""Export BOM CSV from the KiCad schematic.

Two modes per docs/bom-policy.md:
  review  — keeps DNP rows so the reviewer can inspect population decisions.
  release — excludes DNP rows; requires --variant for traceability.

This is not a compliance or supply-chain verification tool.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT_DIR = ROOT / "hardware" / "project"
OUTPUT_DIR = ROOT / "build" / "output"
LOG_DIR = ROOT / "build" / "reports"

FIELDS = "Reference,QUANTITY,Value,Footprint,Manufacturer,MPN,Datasheet,DNP"
LABELS = "Reference,Quantity,Value,Footprint,Manufacturer,MPN,Datasheet,DNP"


def find_kicad_cli():
    from_path = shutil.which("kicad-cli")
    if from_path:
        return from_path
    program_files = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
    install_root = program_files / "KiCad"
    if install_root.exists():
        candidates = sorted(install_root.glob("10.0*/bin/kicad-cli.exe"))
        if candidates:
            return str(candidates[-1])
    raise RuntimeError(
        "Could not find kicad-cli. Add KiCad 10 bin directory to PATH."
    )


def find_schematic(project_dir=None):
    search = Path(project_dir) if project_dir else DEFAULT_PROJECT_DIR
    project_files = sorted(search.glob("*.kicad_pro"))
    if len(project_files) != 1:
        raise RuntimeError(
            f"Expected exactly one .kicad_pro in {search}; "
            f"found {len(project_files)}."
        )
    sch = search / (project_files[0].stem + ".kicad_sch")
    if not sch.is_file():
        raise RuntimeError(f"Missing schematic: {sch}")
    return sch


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Export KiCad BOM. Not a compliance tool."
    )
    parser.add_argument(
        "--mode",
        choices=["review", "release"],
        default="review",
        help="review keeps DNP rows; release excludes them (default: review).",
    )
    parser.add_argument(
        "--variant",
        default=None,
        help="Assembly variant name. Required for --mode release.",
    )
    parser.add_argument(
        "--project-dir",
        default=None,
        help="Directory containing the .kicad_pro file.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    if args.mode == "release" and not args.variant:
        print(
            "ERROR: --variant is required for --mode release.",
            file=sys.stderr,
        )
        return 2

    try:
        cli = find_kicad_cli()
        sch = find_schematic(args.project_dir)
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    bom_path = OUTPUT_DIR / "bom.csv"
    log_path = LOG_DIR / "export_bom.log"

    cmd = [
        cli, "sch", "export", "bom",
        "--output", str(bom_path),
        "--fields", FIELDS,
        "--labels", LABELS,
        "--group-by", "Value,Footprint,Manufacturer,MPN",
        "--string-delimiter", '"',
        "--ref-delimiter", ", ",
        "--ref-range-delimiter", "",
    ]

    if args.mode == "release":
        cmd.extend(["--exclude-dnp", "--variant", args.variant])

    cmd.append(str(sch))

    result = subprocess.run(
        cmd, capture_output=True, text=True,
        encoding="utf-8", errors="replace", check=False,
    )

    log_path.write_text(
        f"Mode: {args.mode}\n"
        f"Variant: {args.variant or 'default'}\n"
        f"Command: {cmd}\n"
        f"Exit code: {result.returncode}\n\n"
        f"--- stdout ---\n{result.stdout}\n"
        f"--- stderr ---\n{result.stderr}\n",
        encoding="utf-8",
    )

    if result.returncode != 0:
        print(f"BOM export FAILED (exit {result.returncode}).", file=sys.stderr)
        return 1

    # Count data rows (lines after the header)
    lines = bom_path.read_text(encoding="utf-8-sig").strip().splitlines()
    data_rows = max(0, len(lines) - 1)

    print(f"BOM exported: {bom_path.relative_to(ROOT).as_posix()}")
    print(f"Mode: {args.mode} | Variant: {args.variant or 'default'}")
    print(f"Data rows: {data_rows}")

    if data_rows == 0:
        print(
            "WARNING: BOM has headers only (no components in schematic). "
            "validate_bom.py will report BLOCKED."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
