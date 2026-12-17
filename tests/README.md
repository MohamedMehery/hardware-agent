# Tests

These tests exercise repository tooling. A passing software test is not
proof of hardware safety, manufacturability, or regulatory compliance.

## Invalid-outline integration regression test

Requirements:

- Python available through `python`
- KiCad CLI 10 available to `tools/run_checks.py`
- The intentionally invalid fixture under `tests/fixtures/invalid-outline/`

Run from the repository root:

    python -m unittest discover -s tests -p "test_*.py" -v

The test invokes the real runner and real KiCad ERC/DRC. It expects:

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
