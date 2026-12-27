"""Isolated unit tests for tools/check_packages.py.

These tests exercise the package consistency checker with synthetic CSV
data only. They do not require KiCad, do not read the repository's real
build/output directory, and do not write to the repository's real
build/reports directory.

Isolation method: the checker is imported from its file path, and its
module-level ``ROOT`` and ``REPORT_PATH`` attributes are redirected into a
per-test temporary workspace with ``unittest.mock.patch.object``. Every
report the checker writes therefore lands under the temporary directory.

Scope note: ``check_packages.py`` checks DATA CONSISTENCY between exported
files only. A ``PASS`` status does not mean a footprint is correct for the
part, that pad geometry is right, or that safety spacing is adequate.

Column names used here are the verified KiCad 10 export names: BOM headers
from `kicad-cli sch export bom` (documented default labels
``Refs,Value,Footprint,Qty,DNP`` and this repository's export_bom.py
labels), and the fixed position-file header
``Ref,Val,Package,PosX,PosY,Rot,Side`` from `kicad-cli pcb export pos
--format csv`.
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
CHECKER_PATH = TOOLS_DIR / "check_packages.py"

# The repository's real report location, captured before any patching so the
# isolation test can prove the checker never writes there.
REAL_ROOT = TOOLS_DIR.parent
REAL_REPORT_PATH = REAL_ROOT / "build" / "reports" / "package_check.json"

# This repository's tools/export_bom.py labels.
BOM_HEADERS = [
    "Reference",
    "Quantity",
    "Value",
    "Footprint",
    "Manufacturer",
    "MPN",
    "Datasheet",
    "DNP",
]

# KiCad 10 `sch export bom` documented default labels.
KICAD_DEFAULT_BOM_HEADERS = ["Refs", "Value", "Footprint", "Qty", "DNP"]

# KiCad 10 `pcb export pos --format csv` fixed header.
POS_HEADERS = ["Ref", "Val", "Package", "PosX", "PosY", "Rot", "Side"]

VALID_BOM_ROW = [
    "R1",
    "1",
    "10k",
    "Resistor_SMD:R_0603_1608Metric",
    "ExampleCorp",
    "EX-10K",
    "https://example.com/EX-10K.pdf",
    "False",
]

VALID_POS_ROW = [
    "R1",
    "10k",
    "R_0603_1608Metric",
    "10.0000",
    "20.0000",
    "0.0000",
    "top",
]


def load_checker():
    """Import tools/check_packages.py without requiring a package layout."""
    spec = importlib.util.spec_from_file_location(
        "check_packages_under_test", CHECKER_PATH
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CheckerTestBase(unittest.TestCase):
    """Base class that redirects checker output into a temp workspace."""

    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory(
            prefix="hardware-agent-check-packages-"
        )
        self.addCleanup(temporary_directory.cleanup)
        self.workspace = Path(temporary_directory.name)

        self.checker = load_checker()

        # Redirect the module-level paths so no report can land in the repo.
        report_path = self.workspace / "reports" / "package_check.json"
        patches = [
            mock.patch.object(self.checker, "ROOT", self.workspace),
            mock.patch.object(self.checker, "REPORT_PATH", report_path),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

        self.report_path = report_path

    def write_csv(self, headers, rows, name):
        """Write a synthetic CSV inside the temporary workspace."""
        path = self.workspace / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(headers)
            writer.writerows(rows)
        return path

    def write_bom(self, rows, headers=BOM_HEADERS, name="bom.csv"):
        return self.write_csv(headers, rows, name)

    def write_pos(self, rows, headers=POS_HEADERS, name="pos.csv"):
        return self.write_csv(headers, rows, name)

    def run_checker(self, bom_path, pos_path=None):
        """Run the checker, capturing stdout and stderr separately.

        Returns (exit_code, stdout, stderr).
        """
        argv = ["--bom", str(bom_path)]
        if pos_path is not None:
            argv.extend(["--pos", str(pos_path)])
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = self.checker.main(argv)
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def read_report(self):
        return json.loads(self.report_path.read_text(encoding="utf-8"))

    def finding_codes(self, report):
        return [finding["code"] for finding in report["findings"]]


class MissingBomTest(CheckerTestBase):
    def test_missing_bom_is_blocked(self):
        missing = self.workspace / "does_not_exist.csv"

        exit_code, _, stderr = self.run_checker(missing)

        self.assertEqual(exit_code, 2)
        self.assertIn("BOM file not found", stderr)
        report = self.read_report()
        self.assertEqual(report["status"], "BLOCKED")


class MissingRequiredColumnTest(CheckerTestBase):
    def test_missing_footprint_column_is_blocked(self):
        headers = [column for column in BOM_HEADERS if column != "Footprint"]
        rows = [
            [
                "R1",
                "1",
                "10k",
                "ExampleCorp",
                "EX-10K",
                "https://example.com/EX-10K.pdf",
                "False",
            ]
        ]
        bom = self.write_bom(rows, headers=headers)

        exit_code, _, stderr = self.run_checker(bom)

        self.assertEqual(exit_code, 2)
        self.assertIn("Footprint", stderr)
        report = self.read_report()
        self.assertEqual(report["status"], "BLOCKED")


class ValidBomOnlyTest(CheckerTestBase):
    def test_valid_bom_without_pos_passes_with_pcb_not_assessed(self):
        bom = self.write_bom([VALID_BOM_ROW])

        exit_code, stdout, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["findings_count"], 0)
        self.assertEqual(report["bom_references"], ["R1"])
        self.assertIsNone(report["pos_references"])
        # PCB-side checks must be explicitly NOT_ASSESSED, not silently
        # skipped.
        self.assertTrue(
            any(
                entry["check"] == "pcb_cross_check"
                for entry in report["not_assessed"]
            )
        )
        # The consistency-only boundary must be stated in the output.
        self.assertIn("data consistency only", stdout)
        self.assertIn("does not mean a footprint is correct", report["scope"])


class KicadDefaultBomLabelsTest(CheckerTestBase):
    def test_kicad_default_bom_labels_are_accepted(self):
        """KiCad 10 default BOM labels are Refs,Value,Footprint,Qty,DNP.

        A default export has no MPN column, so every reference is reported
        as MISSING_MPN (the column is absent, not silently assumed).
        """
        bom = self.write_bom(
            [["R1", "10k", "Resistor_SMD:R_0603_1608Metric", "1", "False"]],
            headers=KICAD_DEFAULT_BOM_HEADERS,
        )

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(self.finding_codes(report), ["MISSING_MPN"])
        self.assertEqual(report["bom_references"], ["R1"])


class MissingFootprintAndMpnTest(CheckerTestBase):
    def test_missing_footprint_and_mpn_fail(self):
        row = list(VALID_BOM_ROW)
        row[BOM_HEADERS.index("Footprint")] = ""
        row[BOM_HEADERS.index("MPN")] = ""
        bom = self.write_bom([row])

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(
            sorted(self.finding_codes(report)),
            ["MISSING_FOOTPRINT", "MISSING_MPN"],
        )


class GroupedReferencesTest(CheckerTestBase):
    def test_grouped_references_are_expanded(self):
        row = list(VALID_BOM_ROW)
        row[BOM_HEADERS.index("Reference")] = "R1, R2, R3"
        row[BOM_HEADERS.index("Quantity")] = "3"
        bom = self.write_bom([row])
        pos = self.write_pos(
            [
                ["R1", "10k", "R_0603_1608Metric", "10.0", "20.0", "0.0", "top"],
                ["R2", "10k", "R_0603_1608Metric", "11.0", "20.0", "0.0", "top"],
                ["R3", "10k", "R_0603_1608Metric", "12.0", "20.0", "0.0", "top"],
            ]
        )

        exit_code, _, _ = self.run_checker(bom, pos)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["bom_references"], ["R1", "R2", "R3"])
        self.assertEqual(report["pos_references"], ["R1", "R2", "R3"])

    def test_range_references_are_expanded(self):
        row = list(VALID_BOM_ROW)
        row[BOM_HEADERS.index("Reference")] = "R1-R3"
        row[BOM_HEADERS.index("Quantity")] = "3"
        bom = self.write_bom([row])

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["bom_references"], ["R1", "R2", "R3"])

    def test_quantity_mismatch_fails(self):
        row = list(VALID_BOM_ROW)
        row[BOM_HEADERS.index("Reference")] = "R1, R2"
        row[BOM_HEADERS.index("Quantity")] = "3"
        bom = self.write_bom([row])

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertIn("QUANTITY_MISMATCH", self.finding_codes(report))


class DuplicateReferenceTest(CheckerTestBase):
    def test_duplicate_reference_fails(self):
        bom = self.write_bom([VALID_BOM_ROW, VALID_BOM_ROW])

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertIn("DUPLICATE_REFERENCE", self.finding_codes(report))


class PcbCrossCheckTest(CheckerTestBase):
    def test_matching_bom_and_pos_pass(self):
        bom = self.write_bom([VALID_BOM_ROW])
        pos = self.write_pos([VALID_POS_ROW])

        exit_code, _, _ = self.run_checker(bom, pos)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["pos_references"], ["R1"])

    def test_ref_on_bom_not_on_pcb_fails(self):
        bom = self.write_bom([VALID_BOM_ROW])
        pos = self.write_pos([])

        exit_code, _, _ = self.run_checker(bom, pos)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertIn("REF_ON_BOM_NOT_ON_PCB", self.finding_codes(report))

    def test_ref_on_pcb_not_on_bom_fails(self):
        bom = self.write_bom([])
        pos = self.write_pos([VALID_POS_ROW])

        exit_code, _, _ = self.run_checker(bom, pos)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertIn("REF_ON_PCB_NOT_ON_BOM", self.finding_codes(report))

    def test_footprint_mismatch_fails(self):
        bom = self.write_bom([VALID_BOM_ROW])
        pos_row = list(VALID_POS_ROW)
        pos_row[POS_HEADERS.index("Package")] = "R_0805_2012Metric"
        pos = self.write_pos([pos_row])

        exit_code, _, _ = self.run_checker(bom, pos)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertIn("FOOTPRINT_MISMATCH", self.finding_codes(report))
        detail = report["findings"][0]["detail"]
        self.assertIn("Resistor_SMD:R_0603_1608Metric", detail)
        self.assertIn("R_0805_2012Metric", detail)

    def test_library_prefix_is_normalized(self):
        """BOM `Library:Item` vs pos `Item` must not be a mismatch."""
        bom = self.write_bom([VALID_BOM_ROW])
        pos = self.write_pos([VALID_POS_ROW])

        exit_code, _, _ = self.run_checker(bom, pos)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertNotIn("FOOTPRINT_MISMATCH", self.finding_codes(report))

    def test_missing_pos_columns_are_blocked(self):
        bom = self.write_bom([VALID_BOM_ROW])
        pos = self.write_pos(
            [["R1", "10k"]], headers=["Ref", "Val"], name="bad_pos.csv"
        )

        exit_code, _, stderr = self.run_checker(bom, pos)

        self.assertEqual(exit_code, 2)
        self.assertIn("Package", stderr)
        report = self.read_report()
        self.assertEqual(report["status"], "BLOCKED")


class VoltagePowerTest(CheckerTestBase):
    def bom_with_rating_columns(self, applied_voltage, voltage_rating,
                                applied_power, power_rating):
        headers = BOM_HEADERS + [
            "AppliedVoltage",
            "VoltageRating",
            "AppliedPower",
            "PowerRating",
        ]
        row = VALID_BOM_ROW + [
            applied_voltage,
            voltage_rating,
            applied_power,
            power_rating,
        ]
        return self.write_bom([row], headers=headers)

    def test_applied_above_rating_fails(self):
        bom = self.bom_with_rating_columns("12", "10", "0.5", "0.25")

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 1)
        report = self.read_report()
        self.assertEqual(
            sorted(self.finding_codes(report)),
            ["POWER_ABOVE_RATING", "VOLTAGE_ABOVE_RATING"],
        )

    def test_applied_within_rating_passes(self):
        bom = self.bom_with_rating_columns("9", "12", "0.1", "0.25")

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["findings_count"], 0)

    def test_only_one_column_supplied_is_not_assessed(self):
        """Comparison runs only when BOTH fields are supplied."""
        headers = BOM_HEADERS + ["AppliedVoltage"]
        row = VALID_BOM_ROW + ["12"]
        bom = self.write_bom([row], headers=headers)

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 0)
        report = self.read_report()
        self.assertEqual(report["status"], "PASS")
        checks = [entry["check"] for entry in report["not_assessed"]]
        self.assertIn("voltage_rating", checks)
        self.assertIn("power_rating", checks)

    def test_blank_rating_is_not_assessed_not_a_failure(self):
        bom = self.bom_with_rating_columns("12", "", "0.5", "0.25")

        exit_code, _, _ = self.run_checker(bom)

        self.assertEqual(exit_code, 1)  # power still above rating
        report = self.read_report()
        self.assertEqual(self.finding_codes(report), ["POWER_ABOVE_RATING"])
        checks = [entry["check"] for entry in report["not_assessed"]]
        self.assertIn("voltage_rating", checks)


class IsolationTest(CheckerTestBase):
    def test_checker_does_not_touch_real_report_path(self):
        real_existed_before = REAL_REPORT_PATH.exists()
        real_bytes_before = (
            REAL_REPORT_PATH.read_bytes() if real_existed_before else None
        )

        bom = self.write_bom([VALID_BOM_ROW])
        self.run_checker(bom)

        # The report was written inside the temporary workspace...
        self.assertEqual(
            self.report_path, self.workspace / "reports" / "package_check.json"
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
