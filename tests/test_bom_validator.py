"""Isolated unit tests for tools/validate_bom.py.

These tests exercise the structural BOM validator with synthetic CSV data
only. They do not require KiCad, do not read the repository's real
build/output directory, and do not write to the repository's real
build/reports directory.

Isolation method: the validator is imported from its file path, and its
module-level ``ROOT`` and ``REPORT_PATH`` attributes are redirected into a
per-test temporary workspace with ``unittest.mock.patch.object``. Every
report the validator writes therefore lands under the temporary directory.

Scope note: ``validate_bom.py`` performs structural field-presence checks
only. A ``PASS`` status is not technical part approval, and it does not
verify MPN authenticity, availability, ratings, or regulatory claims.
"""

import csv
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

TESTS_DIR = Path(__file__).resolve().parent
TOOLS_DIR = TESTS_DIR.parent / "tools"
VALIDATOR_PATH = TOOLS_DIR / "validate_bom.py"

# The repository's real report location, captured before any patching so the
# isolation test can prove the validator never writes there.
REAL_ROOT = TOOLS_DIR.parent
REAL_REPORT_PATH = REAL_ROOT / "build" / "reports" / "bom_validation.json"

HEADERS = [
    "Reference",
    "Quantity",
    "Value",
    "Footprint",
    "Manufacturer",
    "MPN",
    "Datasheet",
    "DNP",
]

VALID_ROW = [
    "R1",
    "2",
    "10k",
    "Resistor_SMD:R_0603",
    "ExampleCorp",
    "EX-10K",
    "https://example.com/EX-10K.pdf",
    "False",
]


def load_validator():
    """Import tools/validate_bom.py without requiring a package layout."""
    spec = importlib.util.spec_from_file_location(
        "validate_bom_under_test", VALIDATOR_PATH
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ValidatorTestBase(unittest.TestCase):
    """Base class that redirects validator output into a temp workspace."""

    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory(
            prefix="hardware-agent-bom-validator-"
        )
        self.addCleanup(temporary_directory.cleanup)
        self.workspace = Path(temporary_directory.name)

        self.validator = load_validator()

        # Redirect the module-level paths so no report can land in the repo.
        report_path = self.workspace / "reports" / "bom_validation.json"
        patches = [
            mock.patch.object(self.validator, "ROOT", self.workspace),
            mock.patch.object(self.validator, "REPORT_PATH", report_path),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

        self.report_path = report_path

    def write_bom(self, headers, rows, name="bom.csv"):
        """Write a synthetic BOM CSV inside the temporary workspace."""
        path = self.workspace / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(headers)
            writer.writerows(rows)
        return path

    def run_validator(self, bom_path):
        """Run the validator, capturing stdout and stderr separately.

        Returns (exit_code, stdout, stderr).
        """
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = self.validator.main(["--bom", str(bom_path)])
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def read_report(self):
        return json.loads(self.report_path.read_text(encoding="utf-8"))


class MissingBomTest(ValidatorTestBase):
    def test_missing_bom_is_blocked(self):
        missing = self.workspace / "does_not_exist.csv"

        exit_code, _, stderr = self.run_validator(missing)

        self.assertEqual(exit_code, 2)
        self.assertIn("BOM not found", stderr)
        report = self.read_report()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["reason"], "BOM file not found")
        self.assertTrue(self.report_path.is_file())


class HeadersOnlyBomTest(ValidatorTestBase):
    def test_headers_only_bom_is_blocked(self):
        bom = self.write_bom(HEADERS, [])

        exit_code, _, _ = self.run_validator(bom)

        self.assertEqual(exit_code, 2)
        report = self.read_report()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["total_rows"], 0)
        self.assertTrue(
            any("headers only" in error for error in report["errors"])
        )


class ValidBomTest(ValidatorTestBase):
    def test_valid_populated_csv_passes(self):
        rows = [
            VALID_ROW,
            [
                "C1",
                "1",
                "100nF",
                "Capacitor_SMD:C_0603",
                "ExampleCorp",
                "EX-104",
                "https://example.com/EX-104.pdf",
                "False",
            ],
        ]
        bom = self.write_bom(HEADERS, rows)

        exit_code, _, _ = self.run_validator(bom)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["total_rows"], 2)
        self.assertEqual(report["errors_count"], 0)


class MissingRequiredColumnTest(ValidatorTestBase):
    def test_missing_required_column_fails(self):
        headers = [column for column in HEADERS if column != "Footprint"]
        rows = [
            [
                "R1",
                "2",
                "10k",
                "ExampleCorp",
                "EX-10K",
                "https://example.com/EX-10K.pdf",
                "False",
            ]
        ]
        bom = self.write_bom(headers, rows)

        exit_code, _, _ = self.run_validator(bom)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertEqual(report["status"], "FAIL")
        self.assertTrue(
            any(
                "Missing required column: Footprint" in error
                for error in report["errors"]
            )
        )


class EmptyRequiredFieldTest(ValidatorTestBase):
    def test_empty_required_field_fails(self):
        row = list(VALID_ROW)
        row[HEADERS.index("Quantity")] = ""
        bom = self.write_bom(HEADERS, [row])

        exit_code, _, _ = self.run_validator(bom)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertEqual(report["status"], "FAIL")
        self.assertTrue(
            any("empty Quantity" in error for error in report["errors"])
        )


class MissingMpnTest(ValidatorTestBase):
    def test_missing_mpn_warns_but_structural_pass_still_occurs(self):
        """Document the current policy: MPN is a review column, not required.

        A blank MPN produces a warning while the structural status remains
        PASS with exit code 0. This PASS only means required columns exist
        and required fields are populated; it is NOT technical part approval
        and does not verify the MPN against a manufacturer source.
        """
        row = list(VALID_ROW)
        row[HEADERS.index("MPN")] = ""
        bom = self.write_bom(HEADERS, [row])

        exit_code, _, _ = self.run_validator(bom)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["errors_count"], 0)
        self.assertGreaterEqual(report["warnings_count"], 1)
        self.assertTrue(
            any("empty MPN" in warning for warning in report["warnings"])
        )
        # The report scope must keep the structural-only boundary explicit.
        self.assertIn("Does NOT verify part authenticity", report["scope"])


class IsolationTest(ValidatorTestBase):
    def test_validator_does_not_touch_real_report_path(self):
        real_existed_before = REAL_REPORT_PATH.exists()
        real_bytes_before = (
            REAL_REPORT_PATH.read_bytes() if real_existed_before else None
        )

        bom = self.write_bom(HEADERS, [VALID_ROW])
        self.run_validator(bom)

        # The report was written inside the temporary workspace...
        self.assertEqual(
            self.report_path, self.workspace / "reports" / "bom_validation.json"
        )
        self.assertTrue(self.report_path.is_file())
        self.assertNotIn(REAL_ROOT, self.report_path.parents)

        # ...and the repository's real report path was left untouched.
        self.assertEqual(REAL_REPORT_PATH.exists(), real_existed_before)
        if real_existed_before:
            self.assertEqual(
                REAL_REPORT_PATH.read_bytes(), real_bytes_before
            )


if __name__ == "__main__":
    unittest.main()
