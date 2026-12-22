# Three-phase protection case study — board partition and interfaces

Concept documentation only. This file is **not** a schematic, a netlist, a KiCad
artifact, a connector drawing, or a safety/compliance approval. It intentionally gives
**no pin numbers, connector sizes, or electrical values**. Decision IDs (`TP-D*`) refer
to [decisions.md](decisions.md); limits of existing skills are in
[framework-gaps.md](framework-gaps.md).

## 1. Domain rules for the three-board concept

1. **Two domains on the main board.** The main board has a **mains-referenced metering
   domain** (RN8302B side of the barrier, with metering-side ground references kept in
   that domain) and an **isolated user side** (MCU side of the barrier, with user-side
   ground returns). Isolation between **RN8302B and MCU** is `ADOPTED_BASIS`
   (`TP-D04`), pending qualified safety review.
2. **Add-ons and stacking headers are user-side only.** Every add-on board, every
   future-expansion add-on position, and every stacking header sits on the **isolated
   user side**. **No mains-referenced signal or metering-side ground may cross stacking
   headers** (`TP-D04`). Supply rails and voltage levels are not specified (`OPEN`).
3. **Meaning of "isolated user side".** It is the adopted topological domain label for
   the MCU/add-on side of the barrier. It is not a claim of touch safety, insulation
   rating, Class I/II status, or regulatory compliance (`TP-D04`, `TP-D14`).
4. **Display optional to main-board operation.** The display is a separate add-on board
   with a front-facing segment LCD, and **the main board must work without the display
   board** (`TP-D09`). Its LCD indication is unavailable when absent; main-board
   startup and non-display functions are not to be gated on display presence.
5. **Plastic enclosure and stacking.** Plastic enclosure and boards stacked on pin
   headers are `ADOPTED_BASIS` (`TP-D13`). Independent mechanical support is an `OPEN`
   mechanical design provision, not adopted basis (`TP-D16`); its need, form, and
   mechanical relationship to headers are `OPEN`. Class I vs Class II stays `OPEN` (`TP-D14`).
6. **Candidate line-protection provisions.** Series resistors and ESD protection on
   user-facing lines are **candidate provisions only, not `ADOPTED_BASIS`** (`TP-D15`,
   status `OPEN`). Their **need, circuits, locations, and values are `OPEN`** (including
   whether places are reserved). No protection performance is claimed or implied.

## 2. Simple block diagram

Block relationships only — **CONCEPT, NOT TO SCALE, NOT A SCHEMATIC**:

```text
CONCEPT BLOCK DIAGRAM — CONCEPT ONLY (not a schematic, not to scale, no pin numbers)

+-- MAIN BOARD (two separated voltage/safety domains on one board) ---------------
|
|  MAINS-REFERENCED METERING DOMAIN (metering-side grounds stay in this domain)
|    * Metering IC: Renergy RN8302B (IC CONFIRMED; exact variant/order code OPEN).
|    * Metering-side power, sensing details, and host-side signals before the
|      isolation barrier: details and values OPEN.
|
|  ===[ ISOLATION BARRIER BETWEEN RN8302B AND MCU: ADOPTED_BASIS (TP-D04) ]===
|      * Location basis: between metering domain and MCU/user domain on main board.
|      * Cross-barrier link specifics (TP-D05) and power crossing barrier (TP-D06):
|        OPEN.
|      * Pending qualified safety review (not performed in this task).
|
|  ISOLATED USER SIDE (MCU side of barrier; user-side ground returns only)
|    * MCU selection: OPEN. STM32F103C8T6 is baseline candidate ONLY (not selected).
|    * User-side logic supply level and source: OPEN (TP-D06).
|
|  Everything leaving MAIN BOARD toward stacking headers below comes ONLY from
|  this ISOLATED USER SIDE sub-domain (never from the metering domain).
+-------------------------------------------------------------------------------

     Header/add-on domain rule (TP-D04):
     - Every stacking header and every add-on board sits on isolated user side.
     - No mains-referenced signal and no metering-side ground crosses headers.
              |
              +---> [Interface (a): display / future-expansion stacking header]
              |       Candidate signal table in Section 3 (allocation OPEN, TP-D11).
              |
              |      v
              |   DISPLAY ADD-ON BOARD (separate board; main board works WITHOUT it)
              |     Voltage/safety domain: isolated user side ONLY; user-side
              |     ground returns ONLY (no metering-side ground).
              |     - Front-facing segment LCD (exact LCD glass part and segment
              |       mapping are OPEN).
              |     - TM1622B: initial, unconfirmed driver reference (TP-D10).
              |       User's preliminary understanding (not datasheet-inspected):
              |       "fixed logic / receives data from the controller".
              |       All OPEN pending authoritative datasheet verification:
              |       behavior, exact package, pinout, protocol roles, SEG/COM, VLCD.
              |     - Backlight / button lines on header: candidate reservations
              |       only (allocation OPEN).
              |     - Supply levels: OPEN. Main-board standalone basis: TP-D09.
              |
              +---> [Interface (b): comms module interface PLACEHOLDER]
                      Placeholder table in Section 4 (every comms specific OPEN).
                      Physical relationship of comms interface to header (a): OPEN.
                      |
                      v
                    COMMS MODULE BOARD OR SOCKET (NOT SELECTED; form OPEN — TP-D12)
                      Voltage/safety domain at module-to-main boundary:
                      isolated user side ONLY (TP-D04); external module/radio
                      ports outside this definition are OPEN.
                      - Module supply rails, levels, ground return grouping: OPEN.
                      - Signal set, protocol, directions, defaults, presence: OPEN.
                      - Antenna keepout: required planning dependency; location,
                        outline, and dimensions OPEN.
                      - Power budget: OPEN — depends on selected module and TP-D06.
```

Future-expansion add-on position(s) on Interface (a) inherit the same isolated-user-side
domain rule. Physical stacking order and whether display and future expansion share
one mated stack or separate positions are `OPEN`.

External contactor control/safe state (`TP-D07`), metering-side sensing, and the RCD /
personnel-protection boundary (`TP-D08`) belong to the system boundary described in
`decisions.md` and [feasibility-draft.md](feasibility-draft.md). None of those external
or metering-side functions is mapped onto stacking headers here.

### Voltage/safety domain summary per board

Supply levels are omitted because no electrical values are decided or given.

| Board | Voltage / safety domain | Ground references allowed on board-to-board headers | Supply values | Standalone / absence rule |
|---|---|---|---|---|
| **Main board** | Mixed-board boundary: mains-referenced metering domain (RN8302B) on one side of the isolation barrier and isolated user side (MCU) on the other (`TP-D04`). | Only **isolated user-side** ground returns may reach stacking headers. Metering-side ground references stay in the metering domain. | `OPEN` (none specified) | MCU/user-side section communicates with RN8302B only across the adopted isolation boundary. **Main board must work without the display board** (`TP-D09`). |
| **Display add-on board** | **Isolated user side only** for all stacking-header signals and supplies. Local LCD segment and backlight interfaces stay in that domain (`TP-D04`, `TP-D09`). | Isolated user-side ground returns only (net naming and return grouping are `OPEN`). | `OPEN` (logic/display/backlight levels and budget `OPEN`) | Optional at runtime for main-board core non-display operation; TM1622B is an initial, unconfirmed display-driver reference (`TP-D10`). |
| **Comms board or socket** | **Isolated user side only** at the module-to-main user-side interface (`TP-D04`). Any external network/radio port behavior of a future module is not defined here (`OPEN`). | Isolated user-side ground returns only; exact return row/count `OPEN`. | `OPEN` (module rails and budget `OPEN`) | Module and separate-board vs socket choice are **not selected (`OPEN`)** (`TP-D12`). Whether main functions depend on comms presence is also `OPEN` (no comms-independence basis was stated). |

## 3. Interface (a) — display / future-expansion stacking header candidates

**Status of this table:** candidate signal reservation proposal only; **the signal plan
and every header assignment remain `OPEN`** pending the MCU selection and MCU pin budget
(`TP-D03`, `TP-D11`). There are **no pin numbers and no connector size** here.

How to read the columns:

- **Signal:** functional candidate names only, not net names, package pins, or MCU port
  names. Lettered labels (`A`, `B`, `C`) only distinguish candidate functions and are
  not connector positions.
- **Baseline vs optional/shared** (candidate planning labels, not human-frozen):
  - `Baseline` — proposed minimum header reservation group for the display/expansion
    header concept (user-side power/returns, presence-detect candidate, and a generic
    display interface group). **Baseline does not make the display board required** for
    main-board operation (`TP-D09`).
  - `Optional/shared` — candidate feature line that may be populated/used optionally
    or share MCU pins or a peripheral bus with other isolated-user-side functions.
    Sharing feasibility, priority, and pin multiplexing are `OPEN`.
- **Direction:** stated from the **main board's** perspective (`Main → add-on` is driven
  toward the add-on; `Add-on → main` is driven toward the main board). Display line
  roles/directions are candidates to verify against an authoritative TM1622B datasheet
  (`TP-D10`, not inspected here); `I2C SDA` is inherently bidirectional data and
  `I2C SCL` controller ownership is marked candidate because final topology is `OPEN`.
- **Domain:** mandatory safety-domain rule (`TP-D04`). Every entry is isolated user
  side only.
- **Default state when add-on is absent or unpowered:** `Absent:` is the behavior with
  nothing mated. `Unpowered:` is the logical target when a board is mated but not
  powered. **Hardware behavior with an unpowered mated add-on (back-feed into the add-on
  or back-feed/loading toward the main board) is not established and is `OPEN`** until
  supply sequencing and any candidate series/ESD provisions are decided (`TP-D06`,
  `TP-D15`, whose need and values are `OPEN`). Only *absence* of the display board
  has the adopted standalone basis (`TP-D09`); even absence of display does not close
  `TP-D07` or `TP-D06`.
- **Presence detect:** how that row relates to add-on presence detection. All methods
  refer, at most, to the candidate presence-detect input near the bottom of this table
  or to firmware policy; no hardware detect-and-isolate circuit is implied and the
  detection circuit/policy is itself `OPEN`.
- **Hot-plug policy:** explicitly **`OPEN`** on every row. Live insertion or removal is
  neither defined nor approved here.

| Signal | Baseline vs optional/shared | Direction | Domain | Default state when add-on is absent or unpowered | Presence detect | Hot-plug policy |
|---|---|---|---|---|---|---|
| User-side logic supply (candidate header feed) | Baseline | Power: main → add-on | Isolated user side (user-side logic supply; level `OPEN`) | Absent: main-board logic supply continues without add-on. Unpowered: no add-on function expected; whether feed is switched, limited, or always present is `OPEN`. | No main dependence on presence signal; feed sequencing with presence `OPEN`. | OPEN |
| Additional user-side peripheral supply (display/backlight candidate rail) | Optional/shared | Power: main → add-on (candidate) | Isolated user side (no metering-side supply) | Absent: main logic operation unaffected; header feed load/availability behavior `OPEN`. Unpowered: powered display/backlight functions unavailable; feed control `OPEN`. | Candidate presence input may inform power policy (`OPEN`). | OPEN |
| User-side ground return A (logic reference) | Baseline | Ground reference (passive return) | Isolated user side (user-side ground only) | Absent: main-board user ground remains on main board. Unpowered: passive reference role only; no active level driven by main for this row. | Passive reference; mating order `OPEN`. | OPEN |
| User-side ground return B (additional user-side logic return) | Baseline | Ground reference (passive return) | Isolated user side (user-side ground only) | Absent: main-board logic return path stays on main board. Unpowered: passive reference only; current sharing between ground rows `OPEN`. | Passive reference; net grouping `OPEN`. | OPEN |
| User-side ground return C (display/backlight return candidate) | Optional/shared | Ground return (add-on loads to user-side reference) | Isolated user side (user-side ground only) | Absent: main logic ground returns unaffected. Unpowered: no add-on load return assumed active; return partitioning and sizing `OPEN`. | Return grouping policy `OPEN` (not a presence detector by itself). | OPEN |
| Display signal A (display interface candidate A) | Baseline | Main → add-on (candidate; direction/protocol `OPEN`) | Isolated user side | Absent: main boots and runs non-display functions; no display activity needed (`OPEN` firmware policy). Unpowered: main startup target unaffected; pin idle/drive policy and back-feed risk `OPEN`. | Candidate presence input may skip display traffic (`OPEN`). | OPEN |
| Display signal B (display interface candidate B) | Baseline | Main → add-on (candidate; direction/protocol `OPEN`) | Isolated user side | Absent: no display traffic needed for main operation; idle pin state policy `OPEN`. Unpowered: main runs target unchanged; driving lines into an unpowered add-on reviewed (`OPEN`). | Candidate presence input use in firmware `OPEN`. | OPEN |
| Display signal C (display interface candidate C) | Baseline | Main → add-on (candidate; direction/protocol `OPEN`) | Isolated user side | Absent: no display update needed by main; inactive logic intent (`OPEN` polarity). Unpowered: main unaffected target; default pin drive and add-on behavior `OPEN`. | Candidate presence input use `OPEN`. | OPEN |
| Backlight supply/enable candidate (on/off function vs feed split `OPEN`) | Optional/shared | Main → add-on (enable or power; `OPEN`) | Isolated user side | Absent: backlight absent and main unaffected. Unpowered: backlight inactive/off target; enable polarity and local driver behavior on display board `OPEN`. | Candidate presence input gating policy `OPEN`. | OPEN |
| Backlight brightness/control candidate (drive method `OPEN`) | Optional/shared | Main → add-on | Isolated user side | Absent: main unaffected; no brightness setting feedback assumed. Unpowered: add-on brightness/control default behavior `OPEN`; main unaffected target. | Candidate presence input use `OPEN`. | OPEN |
| Button input A | Optional/shared | Add-on → main | Isolated user side | Absent: main default is released/inactive intent via main-side bias (`OPEN` values). Unpowered: treat as released target, but leakage/clamp behavior into main `OPEN`; main boot must not wait on add-on button. | Optional firmware qualification by presence (`OPEN`). | OPEN |
| Button input B | Optional/shared | Add-on → main | Isolated user side | Absent: released/inactive logic intent via main-side bias (`OPEN` values). Unpowered: no button press assumed; bias network and false-event filtering `OPEN`. | Optional firmware qualification by presence (`OPEN`). | OPEN |
| UART TX (candidate user-side serial out) | Optional/shared | Main → add-on | Isolated user side | Absent: main transmits to no receiver (no link assumed; non-blocking policy `OPEN`); idle-line intent `OPEN`. Unpowered: TX pin drive policy and back-drive into unpowered add-on `OPEN`. | Candidate presence input before serial session policy `OPEN`. | OPEN |
| UART RX (candidate user-side serial in) | Optional/shared | Add-on → main | Isolated user side | Absent: no incoming frames assumed; inactive input level from main-side bias (`OPEN` values) and ignore-noise policy `OPEN`. Unpowered: link treated unavailable target; add-on leakage driving RX `OPEN`. | Candidate presence input for link validity (`OPEN`). | OPEN |
| I2C SCL (candidate serial clock) | Optional/shared | Main → add-on (clock candidate; controller role `OPEN`) | Isolated user side | Absent: inactive/released clock intent via user-side bias (`OPEN` values/side); main skips or bounds transactions per policy `OPEN`. Unpowered: add-on loading or clock-hold risk and bus recovery policy `OPEN`. | Avoid bus dependence on absent board; presence-check policy `OPEN`. | OPEN |
| I2C SDA (candidate serial data) | Optional/shared | Add-on ↔ main (bidirectional) | Isolated user side | Absent: released/inactive bus intent via bias (`OPEN` values/side). Unpowered: add-on input leakage or data line clamp could hold bus — mitigation/recovery `OPEN`. | Candidate presence input use `OPEN` (not bus-free guarantee). | OPEN |
| Interrupt input from add-on (candidate event/attention line) | Optional/shared | Add-on → main | Isolated user side | Absent: no interrupt pending assumed; inactive state from main-side bias (`OPEN` values/polarity). Unpowered: no valid event source assumed; spurious edge/wake handling `OPEN`. | Firmware may mask events when absent (`OPEN` policy). | OPEN |
| Add-on reset (candidate peripheral/LCD reset output from main) | Optional/shared | Main → add-on | Isolated user side | Absent: main MCU reset and non-display operation unaffected. Unpowered: output state/polarity into an unpowered add-on (`OPEN`) and add-on reset behavior `OPEN`; polarity itself `OPEN`. | Optional reset sequencing with presence (`OPEN`). | OPEN |
| Add-on presence detect (candidate strap/identification input) | Baseline | Add-on → main (passive identity/strap concept; circuit `OPEN`) | Isolated user side | Absent: default interpretation is "add-on not present" via main-side default (`OPEN` polarity/bias); main starts standalone. Unpowered: detectability with add-on unpowered depends on undecided circuit (`OPEN`); main startup never waits on it. | This is the candidate line itself; circuit, pin choice, and readout policy `OPEN`. | OPEN |
| Spare A (future isolated user-side expansion) | Optional/shared | `OPEN` (unassigned role) | Isolated user side | Absent: unused and main unaffected. Unpowered: main-side unassigned/inactive pin intent (`OPEN` firmware setting); no add-on connection assumed. | None assigned (`OPEN`). | OPEN |
| Spare B (future isolated user-side expansion) | Optional/shared | `OPEN` (unassigned role) | Isolated user side | Absent: unused and main unaffected. Unpowered: default unassigned pin behavior (`OPEN`); no add-on function relies on it. | None assigned (`OPEN`). | OPEN |

Notes on specific header rows and reservations:

- **Multiple grounds:** ground returns A, B, and candidate C are **multiple returns on
  the isolated user side only**. They are not three different safety domains, and they
  are never metering-side, mains-referenced, or protective-earth connections. Whether
  they join at one point on the main board, remain separate nets, or how many return
  contacts are actually provided is `OPEN`. Protective-earth routing is not assigned to
  stacking headers here and is entangled with the `OPEN` Class I/II decision (`TP-D14`).
- **I2C bias and sharing:** no pull-up network or values are specified (values and which
  board holds them are `OPEN`). Sharing `I2C` or `UART` between future expansion and
  another isolated-user-side function (including a possible future comms mapping) is a
  candidate only; bus contention/address conflicts and pin multiplexing are `OPEN`.
  UART rows above are general candidates, **not** an assigned comms module link.
- **Display driver candidates (`TP-D10`):** TM1622B is an initial, unconfirmed reference.
  Describing it as "fixed logic / receives data from the controller" is the user's
  preliminary understanding, not an Arena-inspected datasheet. Its behavior, exact
  package, pinout, protocol roles, SEG/COM, and VLCD are `OPEN` pending authoritative
  datasheet verification. The three header lines above are generic isolated-user-side
  candidates only; signal count, directions, protocol roles, and whether any readback
  exists are `OPEN`. No SEG/COM or VLCD connection is assigned on this header.
- **Series resistors and ESD (`TP-D15`):** candidate provisions only, not `ADOPTED_BASIS`
  (`TP-D15` is `OPEN`). Their **need, circuits, locations, and values are `OPEN`**
  (including whether places are reserved, which user-facing lines apply, and main- vs
  add-on board placement). Any header line still stays isolated user side. No protection
  performance, hot-plug tolerance, ESD immunity, or isolation is claimed.

## 4. Interface (b) — communications module interface placeholder

**Adopted boundary around this placeholder (not open):** communications hardware used
as an add-on sits on the **isolated user side** of the RN8302B–MCU isolation barrier,
and **no mains-referenced signal may cross stacking headers** (`TP-D04`).

**Everything specific to the communications module interface is `OPEN`.** Comms module
selection is `OPEN` and the choice between separate board and socket arrangements is not
selected (`TP-D12`). In particular, this placeholder **does not assign** comms to header
(a), to any UART or I2C row above, or to any specific pin position. Rows below use
`OPEN` for the interface specifics; the fixed domain boundary above constrains them.

| Interface item | Placeholder entry | Status | Dependency / review note |
|---|---|---|---|
| Module identity | No communications module selected. | OPEN | Human module selection and authoritative module datasheet required before signal or supply specifics can be filled. |
| Physical form (separate board vs socket) | Separate board or socket; specific choice and structure not selected. | OPEN | `TP-D12` and `TP-D13` (plastic enclosure and pin-header stacking); mechanical support provision is `OPEN` (`TP-D16`), with geometry/drawings later. |
| Physical relationship to Interface (a) | Whether comms uses header (a), a subset/separate position of it, or a dedicated socket/header is undecided. | OPEN | `TP-D11` and `TP-D12`; header count, mating arrangement, and connector sizes are not specified here. |
| Signal set and protocol | Signal names, count, roles, and bus/protocol type are not specified. | OPEN | Module interface specification and MCU resources (`TP-D03`); candidates in Interface (a) are not commitments to comms. |
| Signal directions and logic behavior | Direction per signal, input/output types, logic reference levels, and timing are not specified. | OPEN | Module datasheet and MCU interface review (`TP-D03`); all signals on stacking headers stay isolated user side per `TP-D04`. |
| Module supply and ground specifics | Supply rail count, voltage levels, power-on sequencing, filtering, and exact user-side ground return allocation are not specified. | OPEN | Auxiliary/isolated power architecture (`TP-D06`) and module requirements; only isolated user-side returns are permitted on stacking headers (`TP-D04`). |
| Power-budget dependency | User-side power budget allocation for comms is not established. | OPEN | Depends jointly on (1) selected module's normal and peak demand profile (`OPEN` until module selection) and (2) user-side supply capacity/budget in `TP-D06` alongside MCU, display, and backlight loads (`TP-D09`, Interface (a)). Supply switching and protection values also stay `OPEN` until budget exists. |
| Antenna keepout | Antenna keepout is recorded as a required planning dependency; keepout location, board face, outline, and dimensions are not specified. | OPEN | Depends on selected module's manufacturer antenna/layout guidance and on the plastic enclosure / board-stack geometry (`TP-D13`). Reviewed later with `pcb-layout-planning`; no keepout dimensions or RF performance claim is made here. |
| Presence detection for comms | Whether comms presence is detected, by what pin/strap, and whether main-board functions may depend on comms presence are not decided. | OPEN | Module/board architecture (`TP-D12`); unlike display (`TP-D09`), no main-board-without-comms independence basis is adopted here. |
| Defaults when comms add-on is absent or unpowered | Default line states and main-board startup/bus behavior with comms absent or unpowered are not defined. | OPEN | Must be defined after signals and supplies are chosen, including bus-hold and back-feed review; hot-plug/unpowered safety is not assumed. |
| Reset / enable / interrupt / wake / control lines | Any hardware reset, enable, interrupt, wake, chip-select, or handshake lines are not assigned. | OPEN | Module control interface datasheet and `TP-D03` pin budget. |
| Hot-plug policy | Live insertion/removal behavior and mating sequence for comms hardware are not defined. | OPEN | Explicitly `OPEN`; live insertion/removal is not approved by this placeholder. |
| MCU-side firmware interface | Firmware driver ownership, transport configuration, buffering, and error/restart handling for comms are not defined. | OPEN | `TP-D03` MCU selection, module protocol/firmware documentation, and future system firmware architecture. |

## 5. What remains to close before pin-level or schematic work

- Human selection of exact RN8302B order code (`TP-D02`) and MCU (`TP-D03`), followed
  by source-verified datasheets per [`docs/framework-blueprint.md`](../../docs/framework-blueprint.md)
  (workflow stages 2–5).
- Authoritative TM1622B datasheet verification of behavior, exact package, pinout,
  protocol roles, SEG/COM, and VLCD, plus human selection decision and segment LCD glass
  (`TP-D10`, still initial and unconfirmed); LCD backlight approach stays `OPEN`.
- MCU pin budget resolving `Baseline` vs `Optional/shared` candidates and any shared
  peripherals (`TP-D11`), without reusing the historical M3 pin budget as a selection.
- Auxiliary/isolated power architecture (`TP-D06`), barrier/link details (`TP-D05`)
  and qualified safety review (`TP-D04`).
- Comms module and form-factor choice (`TP-D12`), plus its antenna keepout specifics
  and power budget; contactor control/safe state (`TP-D07`) and personnel protection
  (`TP-D08`) and protection class (`Class I vs Class II`, `TP-D14`) remain separate `OPEN`
  human decisions.
