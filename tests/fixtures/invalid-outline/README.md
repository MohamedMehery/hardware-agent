# Test Fixture: Invalid Board Outline

## Purpose
Verify that the hardware verification system detects
a PCB without a defined board outline.

## Expected Result

- ERC: NO_REPORTED_VIOLATIONS
- DRC: VIOLATIONS_REPORTED
- DRC violation type: invalid_outline
- DRC severity: error
- KiCad DRC exit code: 5
- Manufacturing release: BLOCKED

## Reference Environment

- KiCad: 10.0.9
- Operating system: Windows
- Test type: Negative regression test

This project is intentionally invalid.
Do not repair this fixture.
