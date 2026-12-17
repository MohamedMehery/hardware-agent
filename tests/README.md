# Tests

These tests exercise repository tooling. A passing software test is not
proof of hardware safety, manufacturability, or regulatory compliance.

## L1 — BOM validator unit tests (fast, no KiCad)

`tests/test_bom_validator.py` exercises `tools/validate_bom.py` with
synthetic CSV data only. It does not require KiCad, does not read the real
`build/output/` directory, and redirects the validator's module-level
`ROOT` and `REPORT_PATH` into a temporary workspace so it cannot write to
the real `build/reports/` directory.

Run from the repository root:

    python -m unittest discover -s tests -p "test_bom_validator.py" -v

Use unittest discovery rather than the module-path form
(`python -m unittest tests.test_bom_validator -v`): `tests/` has no
`__init__.py`, and the module-path form failed on Windows with
`ModuleNotFoundError`. Discovery is the portable form.

Covered cases: missing BOM, headers-only BOM, valid populated CSV, missing
required column, empty required field, and missing MPN. A structural `PASS`
is not technical part approval; the validator checks field presence and
consistency only.

## L3 — invalid-outline integration regression test (real KiCad, ~1 min)

Requirements:

- Python available through `python`
- KiCad CLI 10 available to `tools/run_checks.py`
- The intentionally invalid fixture under `tests/fixtures/invalid-outline/`

Run from the repository root:

    python -m unittest discover -s tests -p "test_*.py" -v

This command runs every test, including the L1 unit tests above. The L3
test invokes the real runner and real KiCad ERC/DRC. It expects:

- Runner exit code 1 for the invalid project
- ERC status `NO_REPORTED_VIOLATIONS`
- DRC status `VIOLATIONS_REPORTED`
- Raw KiCad DRC exit code 5
- At least one `invalid_outline` violation with severity `error`
- No modification to the fixture PCB

The unittest command returns 0 when this invalid design is detected as
expected. Reports are written to a temporary directory and removed after
the test.

Do not repair the fixture to make this test pass.

## Agent evaluation scenarios

`tests/agent-evals/` holds manual scenarios for reviewing an agent's
response. They are human-review fixtures with no automated scoring; see
`tests/agent-evals/README.md` for the review workflow and the required
review record.
