# Local tools

`run_checks.py` runs KiCad ERC and DRC locally. It has no third-party Python dependencies.

Run it from the repository root after creating a KiCad project with matching `.kicad_pro`, `.kicad_sch`, and `.kicad_pcb` files in `hardware/project/`:

    py -3 tools/run_checks.py

The tool does not assess CE, FCC, UL, IPC, or other regulatory compliance. Manufacturing export is intentionally not automated yet.
