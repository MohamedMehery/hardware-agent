# Three-phase protection case study — decision register

Documentation only: a human-input decision record for the current three-phase protection
concept. It is not a schematic, a circuit design, a safety review, or a compliance or
manufacturing release record. No electrical values, pin numbers, connector sizes, or
protection distances are specified here.

Related records:

- [board-partition.md](board-partition.md) — main / display / comms block partition and
  interface placeholders derived from this register.
- [framework-gaps.md](framework-gaps.md) — limits of existing repository skills for this
  multi-board task.
- [feasibility-draft.md](feasibility-draft.md) — earlier feasibility draft; its AFE
  comparison content is superseded by notice, while its safety, timing, and RCD
  boundaries still stand.
- [examples/m3-lv-benchmark/README.md](../m3-lv-benchmark/README.md) — historical
  benchmark package kept unchanged for reference.

IDs `TP-D*` belong to this register only. They do **not** define or close the historical
`D1`, `D4`, or `D7` labels referenced as undefined in
`examples/m3-lv-benchmark/README.md`.

## Decision statuses vs blueprint V&V statuses

The statuses below describe **human decision status in this register only**. They are
explicitly distinct from the verification and validation (V&V) statuses in
[`docs/framework-blueprint.md`](../../docs/framework-blueprint.md) under **Status
vocabulary**.

| Register status | Meaning here | What it does **not** mean |
|---|---|---|
| `CONFIRMED` | A human has confirmed this specific selection or fact for the current concept. | Exact order code, package/pinout mapping, prototype performance, safety, or compliance has been verified. |
| `ADOPTED_BASIS` | A human-adopted design basis or boundary used to structure this concept. It guides architecture while stated reviews or sub-details remain pending. | The basis has passed V&V, received safety/compliance approval, or been proven on hardware. |
| `OPEN` | The decision, exact choice, or required detail is undecided or not yet established. Useful candidate definition may continue, but the decision is not concluded. | The item is rejected, fixed by a reference design, or permitted to be guessed. |
| `BLOCKED` | The affected decision or work cannot proceed until a named dependency or human decision is resolved. Defined for completeness here; not used to relabel items explicitly marked `OPEN` by human decision. | That `BLOCKED` is a verification pass or release outcome. |

Blueprint statuses (`OPEN`, `BLOCKED`, `FINDING`, `PASS_WITH_EVIDENCE`, `NOT_ASSESSED`,
and `HUMAN_APPROVAL_REQUIRED`) continue to apply **unchanged** to checks and V&V
records. `CONFIRMED` and `ADOPTED_BASIS` never imply `PASS_WITH_EVIDENCE`. Where
`OPEN` or `BLOCKED` appears below, it describes the decision item only, not a test
result. Product verification levels in `docs/framework-blueprint.md` are not advanced
by this document.

## Owners and review roles

- **Human project owner** in the table below means the accountable human decision
  role for the concept. No named individual is assigned in this repository record.
- Hardware/engineering drafting and future agent assistance can prepare candidates
  and source checks, but cannot close human decisions or approve safety or release.
- **Qualified safety review** means review by an appropriately qualified human
  safety reviewer. It is named as a pending dependency where relevant; it has **not**
  been performed for this concept in this task.

## Decision register

| ID | Decision | Status | Owner | Dependencies | What it affects |
|---|---|---|---|---|---|
| `TP-D01` | Metering IC is **Renergy RN8302B**. ATM90E36A work is **stopped**; the earlier ATM90E36A / ATM90E32AS / ADE9000 candidate comparison is no longer the selection path. | `CONFIRMED` | Human project owner | Human confirmation (given); datasheet/source collection for later review still required. | Metering front-end scope, main-board metering domain, source/datasheet work, future metering host interface and BOM identity. |
| `TP-D02` | Exact RN8302B variant / orderable part code, and package/pinout mapping tied to that exact code. | `OPEN` | Human project owner | Human variant/order-code choice; applicable manufacturer datasheet with revision/sections/date recorded later. | Exact package and footprint mapping, future symbol/pin review, metering support circuitry requirements, BOM line identity. |
| `TP-D03` | MCU selection. **STM32F103C8T6** is a **baseline candidate only, not selected**; the historical M3 pin budget is benchmark scaffolding only. | `OPEN` | Human project owner | Human MCU decision; pin budget for baseline and optional/shared candidates; metering host-link and user-interface requirements. | MCU pin multiplexing, stacking-header signal feasibility, interrupt/UART/I2C allocation, firmware peripheral plan. |
| `TP-D04` | Isolation-barrier location and add-on domain boundary: on the main board, the barrier sits **between RN8302B** (in the mains-referenced metering domain) and **the MCU** (in the **isolated user side**). **All add-on boards and headers sit on the isolated user side; no mains-referenced signal may cross stacking headers.** Pending qualified safety review. | `ADOPTED_BASIS` | Human project owner | Qualified safety review (pending); detailed barrier/link/power implementation (`TP-D05`, `TP-D06`). | Voltage/safety domain of MCU, display board, comms board/socket, future add-ons, and every signal and ground on stacking headers. |
| `TP-D05` | Isolation implementation and RN8302B-to-MCU cross-barrier link specifics: exact metering host protocol/signals, channel directions/count, isolation components, and barrier component selection. | `OPEN` | Human project owner | `TP-D02` (exact RN8302B datasheet context), `TP-D03` (MCU interface), `TP-D06` (isolated/aux power); qualified safety review. | Cross-barrier signal set, isolation component requirements, host timing/buffering review, barrier review evidence. |
| `TP-D06` | Auxiliary and isolated power architecture: power source(s) for metering domain and isolated user domain, whether/how supply power crosses the isolation barrier, rail count/levels, sequencing, load budgets, and power behavior during outages. | `OPEN` | Human project owner | Human power-architecture decision; RN8302B/MCU/add-on load definitions; comms selection (`TP-D12`); qualified safety review of barrier power path. | Header supply candidates and default availability, display/backlight power, comms power budget, brownout/power-loss behavior, contactor coil supply context (`TP-D07`). |
| `TP-D07` | Contactor control and safe state. External contactor control remains a concept boundary; de-energize-to-trip from the earlier draft remains a **proposal**, not adopted here. Coil supply source/domain, driver topology/placement, any isolation path, feedback needs, safe-state definition, restart/lockout, and reset/brownout/power-loss response are undecided. | `OPEN` | Human project owner | Human control/safe-state decision; `TP-D03`, `TP-D06`; end-to-end timing and safety review; qualified safety review where applicable. | Main-board external control boundary (not assigned to stacking headers here), driver/isolation scope, system state machine, timing verification needs. |
| `TP-D08` | Personnel protection and RCD boundary. Personnel protection scope, device selection, and implementation are undecided. Human-specified boundary (not optional): **this concept does not replace a suitable independent RCD or RCBO**. The `OPEN` status on this row applies to personnel protection scope/device/implementation; metering residual-current or imbalance calculations are not RCD functions. | `OPEN` | Human project owner | Human scope/installation decision; independent protection device choice/application review; product/market applicability research. | Permitted claims and labels, equipment-protection vs personnel-protection separation, external protection boundary, risk and validation scope. |
| `TP-D09` | Display board partition and main-board independence: **front-facing segment LCD on a separate add-on board**; **the main board must work without the display board**. | `ADOPTED_BASIS` | Human project owner | Header candidate interface plan (`TP-D11`); mechanical stack plan (`TP-D13`). | Board partition, display-absence startup and non-display operation of main board, firmware display handling, assembly optionality. |
| `TP-D10` | Display driver reference: **TM1622B remains an initial, unconfirmed display-driver reference**. Describing it as "fixed logic / receives data from the controller" is the **user's preliminary understanding only**, **not a datasheet inspected by Arena** (no TM1622B datasheet was inspected for this register). Its **behavior, exact package, pinout, protocol roles, SEG/COM, and VLCD are `OPEN`** pending authoritative datasheet verification. Exact segment LCD glass part and segment mapping also remain `OPEN`. | `OPEN` | Human project owner | Authoritative TM1622B datasheet verification (behavior, exact package, pinout, protocol roles, SEG/COM, VLCD; revision/sections/date recorded later) and human selection decision; segment LCD glass definition. | Display-board circuit-unit scope later, header (a) display candidate lines and their `OPEN` direction/protocol assumptions, MCU-side vs display-board responsibilities. |
| `TP-D11` | Display/future-expansion stacking header signal plan and future hardware/firmware reservation. Candidate signals are reserved in `board-partition.md` and marked `Baseline` or `Optional/shared` as a planning proposal; exact grouping, multiplexing, and MCU assignment remain undecided pending the MCU pin budget. | `OPEN` | Human project owner | MCU choice (`TP-D03`); display reference verification (`TP-D10`); future expansion requirements; user-side power plan (`TP-D06`). | MCU peripheral/pin multiplexing, optional/shared resource conflicts, header definition later, firmware pin-state and reservation policy. |
| `TP-D12` | Communications module and interface. Module is **not selected**; **separate board or socket** arrangement is not selected. Signals, protocol, supplies/levels, connector, presence/control behavior, physical relation to header (a), and MCU-side firmware interface are all undecided. Antenna keepout and power-budget dependencies apply. Must sit on isolated user side per `TP-D04`. | `OPEN` | Human project owner | Human module and form-factor choice; module datasheet/protocol; `TP-D03` pin budget; `TP-D06` power budget. | Interface placeholder (b) in `board-partition.md`, antenna keepout planning, power-budget allocation, keepouts/layout later, comms firmware plan. |
| `TP-D13` | Mechanical stack and enclosure basis: **plastic enclosure** and **pin-header stacking** (**boards stack on pin headers**) are adopted design basis. Protection class (`Class I vs Class II`) remains `OPEN` (`TP-D14`). | `ADOPTED_BASIS` | Human project owner | Stack-order and board-outline details (`OPEN`); enclosure mechanical design review; independent mechanical support is a separate `OPEN` provision (`TP-D16`). | Pin-header stacking arrangement and mating/alignment planning for the plastic enclosure concept. |
| `TP-D14` | Enclosure protection class: **Class I vs Class II remains OPEN** for the plastic enclosure concept. This row records a classification gap, not a classification. | `OPEN` | Human project owner | Human product/installation decision; insulation/isolation architecture (`TP-D04`, `TP-D06`); qualified safety review. | Safety-boundary assumptions, external wiring and user-facing interface treatment, qualification scope (none claimed here). |
| `TP-D15` | Candidate line-protection provisions: series resistors and ESD protection on user-facing lines are **candidate provisions only, not adopted basis**. Their **need, circuits, locations, and values are `OPEN`** (including whether places are reserved at all). No protection performance is claimed or implied. | `OPEN` | Human project owner | Human review of whether such provisions are needed (`OPEN`); user-facing line definition and domain review; later circuit/datasheet review if chosen (`OPEN`). | Any future line-protection choices on user-facing lines and later circuit/layout review (no places reserved by adoption). |
| `TP-D16` | Independent mechanical support provision: **independent mechanical support is an `OPEN` mechanical design provision**, not an adopted human decision. Its need, form, and mechanical relationship to pin-header stacking are `OPEN`. | `OPEN` | Human project owner | Human mechanical design decision with `TP-D13` stack/board-outline review (provision itself `OPEN`). | Future mounting/support geometry and stack mechanical layout planning; nothing fixed here. |

## Boundaries that this register does not relax

- The adopted `isolated user side` label names the MCU/add-on domain relative to the
  RN8302B isolation barrier; it is **not** a claim of touch safety, insulation rating,
  or standards compliance. Qualified safety review is still pending (`TP-D04`).
- Safety-chain distinctions in [feasibility-draft.md](feasibility-draft.md) still
  stand: a command or interrupt is not verified contactor opening, equipment
  protection is not personnel protection, and an anomaly indication is not a proven
  neutral-loss diagnosis.
- Personnel protection scope and implementation are `OPEN` (`TP-D08`); this concept
  does not replace a suitable independent RCD or RCBO.
- No row above is a schematic entry, pin assignment, value selection, or release
  approval. Downstream V&V statuses remain governed by `docs/framework-blueprint.md`.
