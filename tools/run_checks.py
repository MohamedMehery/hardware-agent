#!/usr/bin/env python3
"""Run local KiCad ERC and DRC checks; not compliance certification."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT_DIR = ROOT / "hardware" / "project"
DEFAULT_REPORTS_DIR = ROOT / "build" / "reports"


def resolve_path(value):
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    return path.resolve()


def display_path(path):
    path = Path(path).resolve()
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def find_kicad_cli():
    from_path = shutil.which("kicad-cli")
    if from_path:
        return from_path

    program_files = Path(
        os.environ.get("ProgramFiles", r"C:\Program Files")
    )
    install_root = program_files / "KiCad"

    if install_root.exists():
        candidates = sorted(
            install_root.glob("10.0*/bin/kicad-cli.exe")
        )
        if candidates:
            return str(candidates[-1])

    raise RuntimeError(
        "Could not find kicad-cli. Add KiCad 10's bin directory "
        "to PATH or check the KiCad installation."
    )


def find_project_files(project_argument=None):
    if project_argument is None:
        project_files = sorted(
            DEFAULT_PROJECT_DIR.glob("*.kicad_pro")
        )

        if len(project_files) != 1:
            raise RuntimeError(
                "Expected exactly one top-level .kicad_pro file in "
                "{}; found {}.".format(
                    DEFAULT_PROJECT_DIR,
                    len(project_files),
                )
            )

        project_file = project_files[0].resolve()
    else:
        project_file = resolve_path(project_argument)

        if project_file.suffix.lower() != ".kicad_pro":
            raise RuntimeError(
                "--project must name a .kicad_pro file: {}".format(
                    project_file
                )
            )

        if not project_file.is_file():
            raise RuntimeError(
                "Project file does not exist: {}".format(project_file)
            )

    project_dir = project_file.parent
    schematic_file = project_dir / (
        project_file.stem + ".kicad_sch"
    )
    board_file = project_dir / (
        project_file.stem + ".kicad_pcb"
    )

    missing = [
        path.name
        for path in (schematic_file, board_file)
        if not path.is_file()
    ]

    if missing:
        raise RuntimeError(
            "Missing project files: {}.".format(", ".join(missing))
        )

    return project_file, schematic_file, board_file


def run_check(
    cli,
    label,
    command_parts,
    input_file,
    reports_dir,
    check_schematic_parity=False,
):
    reports_dir.mkdir(parents=True, exist_ok=True)

    report_file = reports_dir / (label + ".json")
    log_file = reports_dir / (label + ".log")

    if report_file.exists():
        report_file.unlink()

    command = [
        cli,
        *command_parts,
        "--format",
        "json",
        "--output",
        str(report_file),
        "--severity-all",
        "--exit-code-violations",
    ]

    if check_schematic_parity:
        command.append("--schematic-parity")

    command.append(str(input_file))

    completed = subprocess.run(
        command,
        cwd=str(input_file.parent),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )

    log_text = (
        "Command: {}\n"
        "Exit code: {}\n\n"
        "--- stdout ---\n{}\n"
        "--- stderr ---\n{}\n"
    ).format(
        command,
        completed.returncode,
        completed.stdout,
        completed.stderr,
    )

    log_file.write_text(log_text, encoding="utf-8")

    report_is_valid_json = False
    diagnostic = ""

    if not report_file.is_file():
        diagnostic = (
            "KiCad did not create the expected JSON report."
        )
    else:
        try:
            json.loads(
                report_file.read_text(encoding="utf-8-sig")
            )
            report_is_valid_json = True
        except (OSError, json.JSONDecodeError) as error:
            diagnostic = (
                "Could not read a valid JSON report: {}".format(
                    error
                )
            )

    if not report_is_valid_json:
        status = "REPORT_ERROR"
    elif completed.returncode == 0:
        status = "NO_REPORTED_VIOLATIONS"
    elif completed.returncode == 5:
        status = "VIOLATIONS_REPORTED"
    else:
        status = "KICAD_CLI_ERROR"

    return {
        "status": status,
        "exit_code": completed.returncode,
        "report": display_path(report_file),
        "log": display_path(log_file),
        "diagnostic": diagnostic,
    }


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Run KiCad ERC/DRC for the main project or an explicit "
            "KiCad project. This is not regulatory certification."
        )
    )
    parser.add_argument(
        "--project",
        help=(
            "Path to a .kicad_pro file. If omitted, discover the "
            "single project under hardware/project/."
        ),
    )
    parser.add_argument(
        "--report-dir",
        default=str(DEFAULT_REPORTS_DIR),
        help=(
            "Directory for generated reports. Defaults to "
            "build/reports/."
        ),
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    reports_dir = resolve_path(args.report_dir)

    try:
        cli = find_kicad_cli()

        project_file, schematic_file, board_file = (
            find_project_files(args.project)
        )

        checks = {
            "erc": run_check(
                cli=cli,
                label="erc",
                command_parts=["sch", "erc"],
                input_file=schematic_file,
                reports_dir=reports_dir,
            ),
            "drc": run_check(
                cli=cli,
                label="drc",
                command_parts=["pcb", "drc"],
                input_file=board_file,
                reports_dir=reports_dir,
                check_schematic_parity=True,
            ),
        }
    except Exception as error:
        print("ERROR: {}".format(error), file=sys.stderr)
        return 2

    clean = all(
        result["status"] == "NO_REPORTED_VIOLATIONS"
        for result in checks.values()
    )

    summary = {
        "project": project_file.stem,
        "project_file": display_path(project_file),
        "kicad_cli": Path(cli).name,
        "overall": (
            "NO_REPORTED_VIOLATIONS"
            if clean
            else "REVIEW_REQUIRED"
        ),
        "scope": (
            "KiCad ERC/DRC only; this is not CE/FCC/UL/IPC "
            "compliance verification or certification."
        ),
        "checks": checks,
    }

    summary_file = reports_dir / "check_summary.json"
    summary_file.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("Project: {}".format(display_path(project_file)))

    for name, result in checks.items():
        print(
            "{}: {}".format(
                name.upper(),
                result["status"],
            )
        )

    print("Summary: {}".format(display_path(summary_file)))
    print(
        "Scope: ERC/DRC only; not regulatory compliance "
        "certification."
    )

    return 0 if clean else 1


if __name__ == "__main__":
    raise SystemExit(main())
