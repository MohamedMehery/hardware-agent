# Framework gaps — multi-board partitioning and interface definition

Documentation-only review of what the **existing repository skills** could not handle
for this three-phase case study. **No new skill was created and `AGENTS.md` was not
edited** in this work, and none of the existing skills, templates, or tools was
modified. This document is not a schematic, safety assessment, or V&V report.

Paths referenced below (all existing in this checkout):

- `.agents/skills/circuit-unit-preparation/SKILL.md` — [skill file](../../.agents/skills/circuit-unit-preparation/SKILL.md)
- `.agents/skills/pcb-layout-planning/SKILL.md` — [skill file](../../.agents/skills/pcb-layout-planning/SKILL.md)
- `.agents/skills/bom-review/SKILL.md` — [skill file](../../.agents/skills/bom-review/SKILL.md)
- `.agents/skills/kicad-verification/SKILL.md` — [skill file](../../.agents/skills/kicad-verification/SKILL.md)
- `AGENTS.md` (referenced only; not edited)
- `docs/framework-blueprint.md` — [blueprint](../../docs/framework-blueprint.md)
- `docs/requirements.md` — [requirements template](../../docs/requirements.md)
- `docs/assumptions.md` — [assumptions template](../../docs/assumptions.md)
- `docs/roadmap.md` — [roadmap](../../docs/roadmap.md)
- `tools/run_checks.py`, `tools/export_bom.py`, `tools/validate_bom.py` — implemented tools
  ([runner](../../tools/run_checks.py), [exporter](../../tools/export_bom.py),
  [validator](../../tools/validate_bom.py))
- Case-study context: [feasibility-draft.md](feasibility-draft.md),
  [decisions.md](decisions.md), [board-partition.md](board-partition.md), and the
  historical [M3 benchmark README](../m3-lv-benchmark/README.md) with
  [connection-table.csv](../m3-lv-benchmark/connection-table.csv) and
  [stm32-pin-budget.csv](../m3-lv-benchmark/stm32-pin-budget.csv).

## 1. What the four existing skills actually cover

| Existing skill | Stated scope and primary artifact | Useful contribution available to this case study | Why that scope does not cover multi-board partitioning / interface definition |
|---|---|---|---|
| `circuit-unit-preparation` (`.agents/skills/circuit-unit-preparation/SKILL.md`) | Prepares **one functional circuit unit** as a review package for manual schematic entry: unit purpose, interfaces/ranges, missing info (`OPEN`/`BLOCKED`), candidate components, a **pin-to-net connection table** (`Ref`, pin function/name, physical pin number, net, basis/status, notes), symbol/package/footprint review points, and blueprint statuses on the unit's findings/checks. Evidence labels are `Supported`, `Proposal`, `Unknown`. | Strong discipline against inventing values, physical pin numbers, or MPNs; allows physical pin numbers to stay `OPEN`; requires source/revision/date evidence for pin claims and `Supported` / `Proposal` / `Unknown` labels. | Its unit of work is a circuit unit entering a schematic, not a system of physical boards and cross-board headers. Its table models component pins to nets on one side of connections, not two mating boards and their runtime states. |
| `pcb-layout-planning` (`.agents/skills/pcb-layout-planning/SKILL.md`) | Plans **one PCB's** layer-count comparison, conceptual floorplan and placement table (`Ref`, `Footprint`, coordinates, rotation, side), routing priorities, return paths, isolation review points, keepouts, and KiCad implementation/review steps. Takes board outline, connectors, footprints, and isolation boundaries as inputs. | Explicitly handles keepouts and isolation review points for a PCB, warns against inventing spacing values, and allows unknown inputs to be marked `OPEN` during conceptual planning. | It places and routes items on an already-conceived PCB. It does not decide which functions belong on main, display, or comms boards, and its main placement schema presumes component references and footprints rather than abstract cross-board signal contracts. |
| `bom-review` (`.agents/skills/bom-review/SKILL.md`) | Reviews a **schematic-derived BOM** for one assembly/variant: DNP/population vs exclusions, field integrity, exact MPN/package/pinout evidence against sources, and separate review dimensions with `PASS`/`FAIL`/`BLOCKED`/`NOT_ASSESSED`. | Later useful to distinguish assembled variants and to verify exact order-code/package claims (for example, after `TP-D02` or `TP-D10` are closed). Explicitly says to report `BLOCKED` or `NOT_ASSESSED` when there is no real component design or requirements are unknown. | BOM population/DNP belongs to manufacturing variants of assemblies. It does not model a board being physically absent at runtime, a mated add-on being unpowered, connector domain rules, or pre-BOM interface architecture. |
| `kicad-verification` (`.agents/skills/kicad-verification/SKILL.md`) | Interprets fresh reports produced by `tools/run_checks.py` for the local KiCad project; separates ERC/DRC findings from setup/report/tool failures. Explicitly does not assess BOM correctness, regulatory compliance, or whether the circuit meets product requirements. | Reinforces that clean ERC/DRC results are narrow representation results and cannot prove safety or requirement fit. | Purely downstream report interpretation for one KiCad project's schematic/PCB. It cannot define boards, author interface tables, or reason about multi-board runtime behavior before schematics exist. |

The implemented tools are likewise downstream/narrow: `tools/run_checks.py` runs local
ERC/DRC, `tools/export_bom.py` exports BOM fields, and `tools/validate_bom.py` checks
BOM field structure. None checks board partitions, connector compatibility, pin
budgets, or power budgets.

## 2. Specific gaps encountered in this case study

### G1. Allocating functions and safety domains across physical boards before schematic units exist

- **Need here:** one main board containing two separated domains — a mains-referenced
  metering domain for RN8302B and an isolated user side for the MCU — with the adopted
  isolation barrier between RN8302B and MCU (`TP-D04`), plus a separate display board
  and a comms hardware block that is a **separate board or socket, not selected**
  (`TP-D09`, `TP-D12`).
- **Why skills could not do it:**
  - `circuit-unit-preparation` starts from an already-identified functional unit and
    turns it into component/pin/net rows for schematic entry. It has no artifact for
    deciding *which board* owns a unit, where the isolation barrier sits relative to
    board boundaries and connectors, or how one PCB can intentionally contain two
    isolated domains while only one of them touches the stacking headers.
  - `pcb-layout-planning` floorplans components on one board. It assumes a board and
    its outline rather than deciding which functions belong on which PCB or what
    should be excluded from a board-level connector.
  - The `docs/roadmap.md` M2/M5 structure names "functional units and interfaces" and
    later "integration between units", but gives no multi-board partition schema that
    binds functional ownership, physical board ownership, and voltage/safety domain
    together.

### G2. Specifying a stacking header as a two-ended, domain-constrained contract

- **Need here:** table (a) in `board-partition.md` covers user-side power, **multiple
  grounds** (several user-side returns, never meter ground), display, backlight,
  buttons, UART, I2C, interrupt, reset, presence detect, and spares with:
  signal, `Baseline` vs `Optional/shared`, direction, domain, default state when the
  add-on is absent or unpowered, presence detect, and hot-plug policy (`OPEN`).
- **Why skills could not do it:**
  - The `circuit-unit-preparation` pin-to-net table describes component pins and nets
    for one unit. It has no fields for reservation class (`Baseline` vs
    `Optional/shared`), per-signal domain, behavior when another board is absent or
    unpowered, presence detection relationship, or hot-plug policy. Directions on its
    table are about a component's functional pin, not about one board's perspective
    toward another board across a connector.
  - None of the skills pairs two connector endpoints across separate boards to check
    direction compatibility, common reference-domain compatibility, and signal-name
    mapping without pin numbers.
  - None enforces the cross-board invariant **no mains-referenced signal on any stacking
    header**. A per-unit review would accept whatever unit boundaries it is given; only
    an explicit system partition rule prevents metering-side signals/grounds or contactor
    circuits from being treated as ordinary header functions.
  - The phrase "multiple grounds" needs domain-specific handling: here it means multiple
    **isolated user-side returns**, not mixing metering ground, user-side ground, and
    protective earth. Existing skills mention grounds/return paths for one board's
    routing, not multiple ground-return candidates constrained by a board-level
    isolation policy and an `OPEN` Class I/II decision.

### G3. Runtime absence, mated-but-unpowered states, and hot-plug policy `OPEN`

- **Need here:** main board must work when the display board is **absent** (`TP-D09`),
  while defaults and risks when any add-on is **present but unpowered** or removed
  while powered must be stated without falsely claiming the hardware is safe.
- **Why skills could not do it:**
  - `bom-review` models **population/DNP in a build variant**. A board omitted from an
    assembly BOM and a board not plugged into a running stack are different things; a
    BOM review cannot establish MCU startup behavior or signal defaults when an add-on
    is absent at runtime.
  - Neither `circuit-unit-preparation` nor `pcb-layout-planning` has a structured place
    for cross-board states such as "main powered, add-on unpowered but mated", where
    input clamping, bus holding on I2C, back-feed on UART or reset lines, and false
    button/interrupt levels matter.
  - `kicad-verification` and the blueprint are explicit that ERC/DRC report violations
    (or report errors) only; they cannot prove standalone behavior without an add-on or
    approve hot-plug. Skills also have no way to represent "hot-plug policy is `OPEN`" as
    an explicit restriction per interface row rather than silently assuming the
    interface can be plugged live.

### G4. Candidate pin-budget reservation (`Baseline` vs `Optional/shared`) with the MCU itself `OPEN`

- **Need here:** reserve candidate signals for future hardware/firmware now, tagged
  `Baseline` or `Optional/shared` pending an MCU pin budget, while MCU selection is
  `OPEN` and STM32F103C8T6 is only a baseline candidate (`TP-D03`, `TP-D11`).
- **Why skills and files could not do it:**
  - `circuit-unit-preparation` allows physical pin numbers to be `OPEN`, which is
    compatible with deferring pin numbers, but it builds a component pin-to-net table,
    not an MCU-centric peripheral budget across competing candidate peripherals
    (display group, backlight, buttons, UART, I2C, interrupt, reset, presence detect,
    spares).
  - None of the skills models **shared/muxed functions** and candidate priority: which
    lines are reserved in a baseline group and which are optional or shared with other
    isolated-user-side peripherals. There is no repository tool for pin counting or
    peripheral-multiplex conflict detection; the only implemented tools are ERC/DRC
    execution and BOM export/structural checks (`docs/framework-blueprint.md`).
  - The historical `examples/m3-lv-benchmark/stm32-pin-budget.csv` and
    `examples/m3-lv-benchmark/connection-table.csv` are **fixed benchmark artifacts**, tied to an ATM90E36A
    digital-core proposal and its exploratory isolation/scaffolding. They are data
    records, not outputs of a reusable pin-budget skill, and cannot be repurposed as the
    current multi-board allocation. Skills do not flag that historical pin budgets
    must not be treated as current product decisions when a selection is superseded.

### G5. Cross-board hardware / firmware ownership and unverified display-driver basis

- **Need here:** TM1622B is an **initial, unconfirmed display-driver reference**
  (`TP-D10`). Describing it as "fixed logic / receives data from the controller" is
  the **user's preliminary understanding**, not a TM1622B datasheet inspected by Arena.
  Its behavior, exact package, pinout, protocol roles, SEG/COM, and VLCD are `OPEN`
  pending authoritative datasheet verification. MCU-side display communication and
  future-expansion/comms firmware interfaces remain `OPEN`.
- **Why skills could not do it:**
  - `circuit-unit-preparation` can describe interfaces and components of one unit, but
    has no cross-board responsibility split that separates preliminary (unverified)
    understanding of controller-fed display hardware on an add-on from MCU firmware
    work before behavior, package, and pinout are sourced.
  - Firmware-dependent defaults (startup pin state before pin configuration, whether
    firmware blocks polling an absent display, masking interrupts or buttons when no
    add-on is present, shared peripheral initialization order) have no home in
    schematic pin-to-net rows, placement tables, BOM review, or ERC/DRC interpretation.
    This matches the system-level scope limits recorded for the circuit-unit skill in
    [feasibility-draft.md](feasibility-draft.md) (§7.2), which notes timing/latency and
    safe-state analysis gaps there; cross-board firmware ownership is likewise outside
    that skill's stated structure.

### G6. A comms interface placeholder where *all specifics* are `OPEN`

- **Need here:** table (b) must be a placeholder in which module identity, board vs
  socket choice, signals, protocol, supplies, defaults, and firmware interface are all
  `OPEN`, yet global domain rules (`TP-D04`) and two dependencies — **antenna keepout**
  and **power budget** — must still be explicitly carried.
- **Why skills could not do it:**
  - `bom-review` explicitly instructs reporting `BLOCKED` or `NOT_ASSESSED` when real
    component design or requirements are unknown. That is the right behavior for a
    review skill, which means it refuses to act as an interface-design placeholder.
  - `circuit-unit-preparation` allows individual fields such as MPN or values to be
    `OPEN`, but its deliverable is still a unit's component and pin-to-net package. It
    has no form for a *module-type-agnostic* placeholder whose connector relationship
    to another header is also `OPEN`.
  - `pcb-layout-planning` **can** take keepouts as layout inputs — it should not be
    criticized as lacking the concept of a keepout. What it does not provide is the
    cross-board dependency model linking (a) an antenna keepout whose dimensions and
    location depend on an unselected module, (b) an undecided physical form (separate
    board vs socket), and (c) plastic-enclosure and multi-board stack geometry
    (`TP-D12`, `TP-D13`). Nor do any skills allocate a **power budget across boards**
    while both the load (module demand profile) and the supply architecture (`TP-D06`)
    are `OPEN`.

### G7. Mechanical stack provisions and candidate line protection ahead of decisions

- **Need here:** plastic enclosure and stacking on pin headers are `ADOPTED_BASIS`
  (`TP-D13`), while **independent mechanical support is an `OPEN` mechanical design
  provision** (`TP-D16`), **Class I vs Class II is `OPEN`** (`TP-D14`), and series
  resistors/ESD protection are candidate provisions only with **need, circuits,
  locations, and values `OPEN`** (`TP-D15`, status `OPEN`).
- **Why skills could not do it:**
  - `pcb-layout-planning` deals with mounting holes, connectors, outlines, and
    placement/routing on a single PCB. Its placement rows are per footprint
    (`Ref`/`Footprint`/position data). It has no cross-board structure that weighs an
    `OPEN` independent mechanical support provision (`TP-D16`) alongside pin-header
    stacking, board outlines, and a plastic enclosure concept (`TP-D13`).
  - Class I vs Class II is an insulation/product-safety classification that cannot be
    closed by layout coordinates or placement statuses, yet it constrains future
    interpretation of user-facing lines and ground references. `pcb-layout-planning`
    rightly forbids inventing isolation spacing values but does not decide or record
    equipment protection-class basis.
  - `circuit-unit-preparation` prepares a functional unit's circuit package. Deciding
    whether series resistors/ESD protection are needed at all, and their candidate
    circuits and locations across user-facing lines before values exist (`TP-D15`),
    cuts across units and board placement rather than fitting one unit package.

### G8. Decision status vs V&V status and BOM-dimension status vocabularies

- **Need here:** record `CONFIRMED` (RN8302B selected while order code is `OPEN`),
  `ADOPTED_BASIS` (isolation boundary pending qualified safety review; mechanical and
  display-partition basis), and `OPEN`/`BLOCKED` without implying any test or review
  passed (`decisions.md`).
- **Why existing files/skills could not do it:**
  - `circuit-unit-preparation` and `pcb-layout-planning` direct users to the blueprint
    status list: `OPEN`, `BLOCKED`, `FINDING`, `PASS_WITH_EVIDENCE`, `NOT_ASSESSED`,
    `HUMAN_APPROVAL_REQUIRED` (`docs/framework-blueprint.md`). Those statuses are
    designed for findings, checks, V&V evidence, and human gates — they have no
    `CONFIRMED` or `ADOPTED_BASIS` value and should not be twisted into one.
  - `bom-review` uses its own per-dimension values (`PASS`, `FAIL`, `BLOCKED`,
    `NOT_ASSESSED`). Neither that set nor the blueprint set expresses "human adopted as
    working basis, pending qualified safety review".
  - `docs/requirements.md` and `docs/assumptions.md` are minimal one-row templates whose
    rows carry a single `OPEN` status column. Their fixed columns do not include both
    decision dependencies and what the decision affects (and assumptions combines an
    assumption/question in one field without a decision-specific status taxonomy).
    Filling a product decision register into either template directly would lose the
    explicit distinction requested between decision status and V&V status.

### G9. Partial supersession and keeping historical pin/interface work from leaking forward

- **Need here:** stop ATM90E36A work and confirm RN8302B; mark only the AFE comparison
  content in `feasibility-draft.md` `SUPERSEDED` while leaving its safety, timing, and
  RCD boundaries standing; mark `examples/m3-lv-benchmark/README.md` historical while
  leaving that package and both CSVs unedited.
- **Why skills could not do it:**
  - All four skills take a current project/schematic/BOM/revision as working input.
    None provides rules for selectively superseding parts of one document while
    explicitly retaining other parts of the *same* document as standing boundaries.
  - None has a rule that a historical benchmark's pin budget, isolator channel
    allocation, or isolated-AFE/MCU domain naming must remain visible as historical
    record without being inherited as the new product's domain plan. In particular, the
    earlier benchmark's two-domain names and pin allocation were benchmark proposals
    for ATM90E36A, not the new RN8302B/MCU architecture.
  - The historical M3 README explicitly says labels `D1`, `D4`, and `D7` are undefined
    in that checkout. Skills provide no naming convention preventing a new decision
    table from accidentally redefining those labels silently; `decisions.md` therefore
    uses scoped IDs `TP-D*` and states they do not define those historical labels.

## 3. Summary matrix

| Task capability | Circuit unit prep | PCB layout planning | BOM review | KiCad verification | Covered by this PR's docs? |
|---|---|---|---|---|---|
| Assign functions to main / display / comms boards | No (one unit) | Partial only after one board exists | No | No | Yes, concept partition (`board-partition.md` §2) |
| Bind voltage/safety domain to each board and header row | No | Isolation review points for one PCB only | No | No | Yes, domain column and `TP-D04` boundary |
| Header reservation classes `Baseline` vs `Optional/shared` | No | No | No (variant DNP is different) | No | Yes, as candidate proposal pending MCU budget (`OPEN`) |
| Defaults for add-on absent vs unpowered and presence-detect column | No | No | No | No | Yes, as intended policy with unpowered-hardware risks marked `OPEN` |
| Hot-plug policy per header row | No | No | No | No | Yes, every row explicitly `OPEN` |
| Comms placeholder with all specifics `OPEN` plus keepout/power-budget dependencies | No | Keepouts on one PCB, not cross-board dependency placeholder | Reports blocked/not assessed | No | Yes, placeholder table (b) |
| Candidate series-resistor/ESD provisions with need, circuits, locations, values `OPEN` | Partial only for open components inside one chosen unit | Places footprints with coordinates, not need/circuit policy | DNP review later, not provision need | No | Yes, as `OPEN` candidates only (`TP-D15`); no performance claim |
| Human `CONFIRMED` / `ADOPTED_BASIS` distinct from V&V statuses | No | No | No | No | Yes, register status key and table |
| Independent mechanical support as an `OPEN` provision separate from stack/class basis | No | Per-PCB mechanical/layout focus only | No | No | Yes, `TP-D16` (`OPEN`) distinct from `TP-D13` (`ADOPTED_BASIS`) |

"Yes" in the last column means **the plain Markdown record in this pull request records
that item explicitly for this case study**. It does **not** mean a repository skill,
schema, or automated checker now enforces it.

## 4. Where existing skills still apply later, and what remains manual

The existing skills are not wrong; they sit at later workflow stages:

- Once exact parts, packages, pinouts, and circuit requirements are sourced, use
  `circuit-unit-preparation` (`.agents/skills/circuit-unit-preparation/SKILL.md`) one
  functional unit at a time for schematic-entry review packages.
- Once footprints, outlines, stack geometry, and sourced layout constraints exist, use
  `pcb-layout-planning` (`.agents/skills/pcb-layout-planning/SKILL.md`) per PCB for
  placement, keepouts, and layout guidance.
- Once schematic-derived BOMs exist, use `bom-review`
  (`.agents/skills/bom-review/SKILL.md`) for assembly-variant and part-evidence review.
- Once a local KiCad project exists and `tools/run_checks.py` has been run locally on
  that revision, use `kicad-verification`
  (`.agents/skills/kicad-verification/SKILL.md`) to interpret the fresh reports.

Until or unless the framework adds support elsewhere (not done in this task), these
cross-board checks stay **manual integration review** items under
`docs/framework-blueprint.md` stage 5 and `docs/roadmap.md` M5:

1. Connector-endpoint matching between mating boards (signal correspondence and
   direction compatibility) once connector positions are actually defined.
2. Domain audit proving no metering-side/mains-referenced signal or ground reaches a
   stacking header, while multiple user-side returns keep their intended grouping.
3. MCU pin-budget count and peripheral-multiplex conflict review after a real MCU is
   selected (`TP-D03`, `TP-D11`), plus firmware default-pin-state review.
4. Power-budget and sequencing review across user-side loads including backlight and
   any comms module (`TP-D06`, `TP-D12`), together with unpowered-add-on back-feed and
   bus-hold review before values are chosen, and candidate series/ESD provision review
   (need, circuits, locations, and values all `OPEN` in `TP-D15`).
5. Qualified safety review of the adopted isolation boundary and mechanical/enclosure
   protection basis (`TP-D04`, `TP-D14`), and explicit human disposition of personnel
   protection while keeping the independent RCD/RCBO boundary (`TP-D08`).

None of the items in this list was executed or passed in this task. This PR makes only
documentation changes.
