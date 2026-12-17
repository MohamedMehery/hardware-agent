# Hardware Agent Workspace

This repository is a starter workspace for a KiCad-based hardware project.

## Current status

- The repository scaffold is not a compliance certificate.
- KiCad ERC/DRC results are design checks, not proof of CE, FCC, UL, or IPC compliance.
- Do not generate manufacturing outputs until the board and fabricator requirements have been reviewed.

## Layout

- `hardware/project/`: KiCad project files.
- `docs/`: requirements, assumptions, and release checklist.
- `compliance/`: product profile, traceability, risks, and evidence.
- `rules/`: project and fabricator constraints.
- `tools/`: deterministic local tools.
- `build/reports/`: ERC/DRC reports.
- `build/output/`: generated manufacturing files; ignored by Git by default.
