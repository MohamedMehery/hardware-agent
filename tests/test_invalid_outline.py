"""Integration regression test for the intentionally invalid PCB."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "tools" / "run_checks.py"
FIXTURE_PROJECT = (
    ROOT
    / "tests"
    / "fixtures"
    / "invalid-outline"
    / "board.kicad_pro"
)
FIXTURE_PCB = FIXTURE_PROJECT.with_suffix(".kicad_pcb")


def path_from_summary(value):
    path = Path(value)
    if not path.is_absolute():
        path = ROOT / path
    return path


class InvalidOutlineRegressionTest(unittest.TestCase):
    def test_runner_detects_invalid_outline_without_editing_fixture(self):
        original_pcb = FIXTURE_PCB.read_bytes()

        with tempfile.TemporaryDirectory(
            prefix="hardware-agent-invalid-outline-"
        ) as temporary_directory:
            report_dir = Path(temporary_directory)

            command = [
                sys.executable,
                str(RUNNER),
                "--project",
                str(FIXTURE_PROJECT),
                "--report-dir",
                str(report_dir),
            ]

            completed = subprocess.run(
                command,
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )

            process_output = (
                "\n--- stdout ---\n"
                + completed.stdout
                + "\n--- stderr ---\n"
                + completed.stderr
            )

            # The runner must reject the invalid design with exit 1.
            self.assertEqual(
                completed.returncode,
                1,
                msg=process_output,
            )

            summary_file = report_dir / "check_summary.json"
            self.assertTrue(
                summary_file.is_file(),
                msg="Runner summary was not created." + process_output,
            )

            summary = json.loads(
                summary_file.read_text(encoding="utf-8-sig")
            )

            checked_project = path_from_summary(
                summary["project_file"]
            ).resolve()

            self.assertEqual(
                checked_project,
                FIXTURE_PROJECT.resolve(),
                msg="The runner checked the wrong project.",
            )

            self.assertEqual(
                summary["overall"],
                "REVIEW_REQUIRED",
            )

            self.assertEqual(
                summary["checks"]["erc"]["status"],
                "NO_REPORTED_VIOLATIONS",
            )

            drc_result = summary["checks"]["drc"]

            self.assertEqual(
                drc_result["status"],
                "VIOLATIONS_REPORTED",
            )
            self.assertEqual(drc_result["exit_code"], 5)

            drc_report_file = path_from_summary(
                drc_result["report"]
            )
            drc_report = json.loads(
                drc_report_file.read_text(encoding="utf-8-sig")
            )

            outline_errors = [
                violation
                for violation in drc_report.get("violations", [])
                if violation.get("type") == "invalid_outline"
                and violation.get("severity") == "error"
            ]

            self.assertTrue(
                outline_errors,
                msg=(
                    "Expected invalid_outline/error in the DRC report; "
                    "got:\n"
                    + json.dumps(drc_report, indent=2)
                ),
            )

        self.assertEqual(
            FIXTURE_PCB.read_bytes(),
            original_pcb,
            msg="The verification run modified the invalid fixture.",
        )


if __name__ == "__main__":
    unittest.main()
