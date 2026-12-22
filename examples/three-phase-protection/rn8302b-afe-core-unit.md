# RN8302B V3 AFE core — paper-only circuit-unit package

**Review package only.** This is documentation for manual schematic entry and review, not a schematic, netlist, PCB, completed circuit, safety assessment, or manufacturing release. No KiCad files are created or modified. The metering domain is **mains-referenced**; a nominal 3.3 V rail does **not** make it safe to touch. No sensing circuits, isolation distances, or safety claims are provided.

## Purpose, basis, and boundaries

- **Purpose:** prepare an RN8302B V3 AFE core connection plan for human review, with deliberately open analog-input and external-interface decisions.
- **Related decisions:** `TP-D01` (RN8302B confirmed), `TP-D02` (exact order code/package mapping open), `TP-D04` (metering-to-MCU isolation boundary adopted but pending qualified review), `TP-D05` (cross-barrier link open), `TP-D06` (power architecture open), in [decisions.md](decisions.md). See [board-partition.md](board-partition.md): this IC is in the **mains-referenced metering domain**, not on the isolated user side or stacking headers.
- **Source checked:** attached `RN830x_RN730x-v3-datasheet.pdf`, SHA-256 `E1743F6E34AC1230F5898EE38159CFCFD7C943ED5D514F513B146681AFC3B5DF`, printed `Rev1.5`, revision history dated 2024-02-02 (PDF p.2), 40 pages; checked 2026-12-22 UTC. The RN8302B V3 pin table is pp.9–14; the package pinout is Fig. 3-1, p.15. Typical-application drawings are pp.20–21. **No older manual was used as evidence for V3 facts.**
- **Status meanings in this package:** `SUPPORTED` = the stated pin identity/handling or printed value is in the cited V3 source; `PROPOSAL` = a candidate net/selection not approved; `OPEN` = leave unresolved. Pin rows include a page citation and status. A pin's supported handling does not make a selected net a supported choice.
- **Board boundary:** SPI labels below stop at the RN8302B. MCU selection, isolation/link circuitry, metering-domain power source, and any supply crossing the barrier remain `OPEN`. Do not route any of these mains-referenced nets to a stacking header.

## Pin-to-net table (all 44 pins)

| Ref | Pin function/name | Physical pin number | Net | Basis/status | Notes |
|---|---|---:|---|---|---|
| U1 | NC | 1 | No net (floating) | **SUPPORTED** — V3 pp.9, 15 | Datasheet explicitly says leave floating; no-connect flag permitted. |
| U1 | NC | 2 | No net (floating) | **SUPPORTED** — V3 pp.9, 15 | Datasheet says NC, floating; no-connect flag permitted. |
| U1 | REFV | 3 | `REFV` (local decoupling node) | **SUPPORTED** — V3 pp.9, 15 | Reference I/O; 1 µF and 0.1 µF to AGND (parts list). Do not infer use as an external reference input. |
| U1 | IAP | 4 | `IAP` named stub only | **OPEN** — V3 pp.9, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | IAN | 5 | `IAN` named stub only | **OPEN** — V3 pp.9, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | AGND | 6 | `AGND` | **SUPPORTED** — V3 pp.9, 15 | Analog ground pin. How AGND joins DGND is OPEN. |
| U1 | IBP | 7 | `IBP` named stub only | **OPEN** — V3 pp.9, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | IBN | 8 | `IBN` named stub only | **OPEN** — V3 pp.10, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | AVCC | 9 | `AVCC`, candidate feed from `DVCC` through 10 Ω | **PROPOSAL** — V3 pp.10, 20, 32 | 10 Ω link appears in typical application drawing p.20. Proposed 3.3 V nominal only; see supply conflict and evaluation below. |
| U1 | ICP | 10 | `ICP` named stub only | **OPEN** — V3 pp.10, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | ICN | 11 | `ICN` named stub only | **OPEN** — V3 pp.10, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | VAP | 12 | `VAP` named stub only | **OPEN** — V3 pp.10, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | VAN | 13 | `VAN` named stub only | **OPEN** — V3 pp.10–11, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | VBP | 14 | `VBP` named stub only | **OPEN** — V3 pp.11, 15 | Analog sampling input; p.11 wording has a positive/negative description slip; pin label/number cross-check p.15. No sensing circuit, rail tie, or no-connect flag. |
| U1 | VBN | 15 | `VBN` named stub only | **OPEN** — V3 pp.11, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | VCP | 16 | `VCP` named stub only | **OPEN** — V3 pp.11, 15 | Analog sampling input; p.11 wording has a positive/negative description slip; pin label/number cross-check p.15. No sensing circuit, rail tie, or no-connect flag. |
| U1 | VCN | 17 | `VCN` named stub only | **OPEN** — V3 pp.11–12, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | INP | 18 | `INP` named stub only | **OPEN** — V3 pp.12, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | INN | 19 | `INN` named stub only | **OPEN** — V3 pp.12, 15 | Analog sampling input; no sensing circuit, rail tie, or no-connect flag. |
| U1 | RA | 20 | `AGND` | **SUPPORTED** — V3 pp.12, 15 | Reserved pin; datasheet requires analog ground. |
| U1 | NC | 21 | `AGND` | **SUPPORTED** — V3 pp.12, 15 | Although named NC, V3 explicitly says connect to analog ground. **Do not place a no-connect flag.** |
| U1 | CF5 | 22 | `CF5` named stub only | **OPEN** — V3 pp.12, 15 | Pin/output identity supported; output configuration/use and off-chip destination open. No rail tie or no-connect flag. |
| U1 | CF4 | 23 | `CF4` named stub only | **OPEN** — V3 pp.12, 15 | Pin/output identity supported; output configuration/use and off-chip destination open. No rail tie or no-connect flag. |
| U1 | CF3 | 24 | `CF3` named stub only | **OPEN** — V3 pp.12, 15 | Pin/output identity supported; output configuration/use and off-chip destination open. No rail tie or no-connect flag. |
| U1 | CF2 | 25 | `CF2` named stub only | **OPEN** — V3 pp.12, 15 | Pin/output identity supported; output configuration/use and off-chip destination open. No rail tie or no-connect flag. |
| U1 | CF1 | 26 | `CF1` named stub only | **OPEN** — V3 pp.12, 15 | Pin/output identity supported; output configuration/use and off-chip destination open. No rail tie or no-connect flag. |
| U1 | RSTN | 27 | `RSTN`; candidate 1 kΩ pull-up to `DVCC`, external drive option | **PROPOSAL** — V3 pp.12, 15, 20–21 | Active-low; internally floating. V3 allows external supply connection or 1 kΩ pull-up; direct tie is drawn on pp.20–21. **Final choice OPEN**; compare below. |
| U1 | DVCC | 28 | `DVCC` (proposed 3.3 V nominal) | **PROPOSAL** — V3 pp.12, 15, 32 | Never use 5 V. The pin-row 5 V text conflicts with V3 operating table; see OPEN items. Decouple to DGND. |
| U1 | DGND | 29 | `DGND` | **SUPPORTED** — V3 pp.12, 15 | Digital ground pin. AGND-to-DGND joining method remains OPEN. |
| U1 | NC | 30 | `DGND` (selected candidate) | **PROPOSAL** — V3 pp.12, 15 | V3 permits floating **or** DGND. This package proposes DGND; because it is not left floating, do not use a no-connect flag. |
| U1 | INTN1 | 31 | `INTN1` named stub only | **OPEN** — V3 pp.13, 15 | Pin identity/active-low interrupt behavior supported; destination, bias/use, and firmware handling open. No rail tie or no-connect flag. |
| U1 | SDO | 32 | `SDO` | **SUPPORTED** — V3 pp.13, 15 | Named SPI net only; no MCU or off-chip connection assigned. |
| U1 | SCLK | 33 | `SCLK` | **SUPPORTED** — V3 pp.13, 15 | Named SPI net only; no MCU or off-chip connection assigned. |
| U1 | SCSN | 34 | `SCSN` | **SUPPORTED** — V3 pp.13, 15 | Active-low chip select. V3 does not specify internal floating or a pull-up; pull-up choice OPEN. |
| U1 | SDI | 35 | `SDI` | **SUPPORTED** — V3 pp.13, 15 | Named SPI net only; no MCU or off-chip connection assigned. |
| U1 | XO | 36 | `XO` (crystal-mode node, proposed) | **PROPOSAL** — V3 pp.13, 15, 20–21 | Crystal output. Crystal-mode selection is a proposal; crystal and capacitor relation OPEN. |
| U1 | XI | 37 | `XI` (crystal-mode node, proposed) | **PROPOSAL** — V3 pp.13, 15, 20–21 | Crystal or external clock input. This package proposes crystal mode; external-clock implementation is OPEN. |
| U1 | VO | 38 | `VO` (local decoupling node only) | **SUPPORTED** — V3 pp.13, 15, 20–21 | 4.7 µF and 0.1 µF to DGND; V3 says no external load. |
| U1 | DGND | 39 | `DGND` | **SUPPORTED** — V3 pp.13, 15 | Digital ground pin. |
| U1 | DVCC | 40 | `DVCC` (proposed 3.3 V nominal) | **PROPOSAL** — V3 pp.13, 15, 32 | Never use 5 V. Same rail proposal and OPEN supply conflict as pin 28; decouple to DGND. |
| U1 | RB | 41 | `DGND` (selected candidate) | **PROPOSAL** — V3 pp.13–14, 15 | RN8302B reserved-pin instruction allows DVCC or DGND. DGND is proposed to avoid an unnecessary high strap; no behavior beyond that choice is inferred. |
| U1 | PM | 42 | `DGND` (strap proposed for PM=0) | **PROPOSAL** — V3 pp.13–14, 15 | Internally floating; ground selects default EMM rather than SLM. Strap choice is a proposal, not a firmware-mode approval. |
| U1 | RC | 43 | `DGND` | **SUPPORTED** — V3 pp.14–15 | Reserved pin; V3 says connect to digital ground. |
| U1 | NC | 44 | No net (floating) | **SUPPORTED** — V3 pp.14–15 | V3 explicitly says RN8302B NC, floating; no-connect flag permitted. |

**Analog stubs:** pins 4, 5, 7, 8, 10–19 are all 14 analog inputs. Preserve the names above as unconnected named stubs for review only; do not add sensing networks, supply/ground ties, or no-connect flags. CF1–CF5 and INTN1 are also named stubs with connection/use `OPEN`—not no-connects or rail ties.

**Supported handling vs proposed net:** Pins 9, 28, 40, 30, 41, 42, 36, 37 and 27 have V3-supported identities/handling, but the selected rail, reserved-pin tie, mode strap, clock configuration, reset implementation, or other net choice shown is a **proposal**, not a datasheet mandate.

## Parts list

MPN, package/footprint, tolerance, voltage/current/power ratings, temperature rating, and sourcing status are **OPEN for every purchasable item**. Values below are either printed in the V3 pin instructions/application drawings or explicitly identified as a proposal/inference. Do not interpret this as a released BOM.

| Ref / item | Value | Connection / purpose | Page | MPN, package, ratings |
|---|---|---|---|---|
| U1 | RN8302B V3, LQFP44 family package | Metering AFE core | 8–9, 15, 37 | **OPEN** exact orderable code; package/pin mapping must be tied to chosen code |
| Rail | 3.3 V nominal (**PROPOSAL**) | DVCC; AVCC candidate feed via series 10 Ω. **No 5 V.** Source and rail architecture OPEN. | 6, 10, 12–13, 20–21, 31–33 | Source, tolerance, current capability and ratings OPEN |
| R_AVCC | 10 Ω (drawn reference value) | Series link from DVCC/digital supply to AVCC; assess voltage drop and AVCC/DVCC relationship under load before adoption. | 20 (also 21) | MPN, package, tolerance, power rating OPEN |
| C_REFV1 | 1 µF | REFV to AGND | 9, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| C_REFV2 | 0.1 µF | REFV to AGND, in parallel with C_REFV1 | 9, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| C_AVCC1 | 4.7 µF | AVCC to AGND | 10, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| C_AVCC2 | 0.1 µF | AVCC to AGND, in parallel with C_AVCC1 | 10, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| C_DVCC1 | 4.7 µF | DVCC to DGND | 12–13, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| C_DVCC2 | 0.1 µF | DVCC to DGND, in parallel with C_DVCC1 | 12–13, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| C_VO1 | 4.7 µF | VO to DGND; local decoupling only | 13, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| C_VO2 | 0.1 µF | VO to DGND, in parallel with C_VO1; no external load on VO | 13, 20–21 | MPN, package, dielectric, voltage/rating OPEN |
| X1 | 8.192 MHz crystal (typical) | XI–XO in crystal mode; exact crystal not selected | 6, 13, 20–21, 31 | MPN, package, load/ESR/rating OPEN; V3 recommends ESR <100 Ω for >10× startup margin (p.13) |
| C_XI, C_XO | 15 pF each (as drawn) | XI-to-ground and XO-to-ground, per typical application drawing; selection/consistency is an **OPEN inference**, not approved values | 13, 20–21, 31 | MPN, package, tolerance, dielectric, ratings OPEN |
| R_RST (candidate) | 1 kΩ pull-up (alternative implementation) | DVCC to RSTN; permits external drive to sink current. Final reset topology OPEN. | 12, 20–21 | MPN, package, tolerance, power rating OPEN |
| PM strap | Direct DGND strap (proposal) | PM=0, default EMM | 13–14 | Implementation details/ratings OPEN; no value stated for a pull-down |
| RB strap | Direct DGND strap (proposal) | One of two allowed reserved-pin choices (DVCC or DGND) | 13–14 | Implementation details/ratings OPEN |

### Specific design-basis evaluations

**3.3 V proposal / supply conflict.** The V3 family feature and electrical table use 3.3 V (p.6; AVCC and DVCC table 3.0–3.6 V on p.32), while the pin rows on pp.10, 12–13 also print `3.3V±10%、5V±10%`. The absolute-limit pages further give a `DVcc to DGND` maximum of +3.7 V and a `DVCC to AVCC` limit of ±0.3 V (pp.32–33). Therefore this paper package proposes **3.3 V nominal only and explicitly excludes 5 V**, but manufacturer clarification and final power review remain OPEN; do not treat the proposal as resolved operating approval.

**AVCC 10 Ω link.** The RN8302B/RN7302 typical-application drawing p.20 shows AVCC supplied through a 10 Ω series resistor from the digital-supply/DVCC node, with separate AVCC and DVCC bypass pairs. The p.21 drawing shows the related supply arrangement with a 10 Ω link. This is evidence that the link is drawn, not proof it suits this use. Keep it as a **PROPOSAL** pending rail-current/voltage-drop review, regulator/source behavior, capacitor placement review, and check of V3's AVCC/DVCC constraints (p.33). The reference drawings also include battery-switching context; this package does not adopt that power architecture.

**AGND / DGND.** Keep the nets separately named in the paper schematic. The V3 table assigns REFV/AVCC/RA/NC pin 21 handling to AGND and digital supplies/VO to DGND (pp.9–13), but the application figures' generic ground symbols do not settle the AGND–DGND joining method. **Join method and location are OPEN**; no joining element or implicit common ground is selected here.

**PM strap.** V3 says PM is internally floating and for RN8302B `PM=1` selects default SLM while `PM=0` selects default EMM; it allows an external 1 kΩ pull-up or ground (pp.13–14). Propose a **direct DGND strap** for PM=0 so the default is the metering mode rather than sleep. Human approval and firmware startup/mode behavior remain open.

**RB choice.** V3 explicitly permits RN8302B RB to connect to either DVCC or digital ground (p.13). Propose **DGND** as a simple defined low strap and to avoid an unnecessary high connection on a reserved pin. The datasheet does not state a functional advantage; the choice is not a verified requirement.

**RSTN options and sink current.** V3 describes active-low RSTN as internally floating and says to connect to an external supply or use a 1 kΩ pull-up (p.12). The typical-application drawing ties RSTN directly to the digital-supply rail without a series resistor (pp.20–21). A direct tie follows that drawing but supplies no independent low-drive interface: an external driver pulling low against a live rail would contend with the rail. A 1 kΩ pull-up to DVCC plus an external open-drain/otherwise suitable drive path is a **candidate**, not a final topology. At 3.3 V nominal, ideal pull-up current while asserted low is `I = V/R = 3.3 V / 1,000 Ω = 3.3 mA`; using the V3 operating-table endpoints 3.0–3.6 V gives 3.0–3.6 mA for an ideal 1 kΩ resistor, before resistor tolerance and leakage. The external driver must be selected and verified to sink at least the applicable current while meeting the required low level. V3 does not specify RSTN VIL/VIH or minimum low-pulse width (p.32); **final choice remains OPEN**.

**SCSN pull-up.** V3 only states that SCSN is active-low (p.13); it does not state that it floats internally or specify a pull-up. **Pull-up value/presence and reset/default behavior are OPEN.** Do not import older-manual recommendations into this V3 package.

**Crystal load-capacitance check — INFERENCE, not a V3-defined model.** V3 gives XI typical load capacitance 15 pF (p.13), draws two external 15 pF capacitors to ground around the 8.192 MHz crystal (pp.20–21), and lists `Cxi = 15 pF`, `Cxo = 15 pF` (p.31). V3 does not explain whether those Cxi/Cxo numbers are pin capacitances to be added to the external components or how to account for stray capacitance (O9 in [rn8302b-afe-core.md](rn8302b-afe-core.md)). Under the **conditional inference** that each listed pin capacitance is in parallel with its external shunt capacitor, each side is `15 pF + 15 pF = 30 pF`; the effective series combination is `CL,eff = (30 × 30)/(30 + 30) = 15 pF`. With positive effective stray contribution `Cstray`, the simplified load estimate is `CL ≈ 15 pF + Cstray`, hence greater than 15 pF. On the alternative interpretation that only the two external 15 pF capacitors contribute, their series equivalent is `15 × 15/(15 + 15) = 7.5 pF`, before stray. Thus the drawn pair plus stated pin capacitances reaches 15 pF only under the idealized zero-stray conditional model; it is **not demonstrably consistent** with a 15 pF crystal load once stray is included. The meaning of the V3 values and the correct crystal/capacitor selection need manufacturer clarification or V3-specific application guidance. Do not silently alter the drawing's 15 pF values or assert a finalized load.

## KiCad manual-entry steps

1. Before schematic entry, resolve the exact RN8302B orderable code and confirm that its manufacturer package/pin mapping is the V3 LQFP44 mapping (the family/package evidence is on V3 pp.8–9, 15; exact code remains OPEN). Select a library symbol only after a pin-by-pin number/name audit against this table and Fig. 3-1 p.15.
2. Place a single RN8302B symbol and use explicit power/net labels: `AGND`, `DGND`, `AVCC`, `DVCC`, `REFV`, `VO`. Keep `AGND` and `DGND` separate until their joining method is decided. Use 3.3 V as a visibly marked **proposal** only; never place a 5 V tie.
3. Add the listed local decoupling values and show the candidate 10 Ω AVCC link as a reviewable proposal. Keep VO decoupling local with no output load. Do not assume a power-source or battery-switching circuit.
4. Add the PM and RB straps as proposals, and show RSTN's pull-up/external-drive implementation only as an explicitly unresolved candidate. Leave SCSN pull-up unpopulated/unassigned until V3 evidence or a human decision resolves it.
5. Name XI/XO and show crystal mode only as a proposal; flag the two 15 pF capacitors and calculated load relationship for review. No 10 MΩ external resistor is proposed: V3 states the bias resistor is integrated (p.13).
6. Draw all 14 analog input pins as named stubs. Draw CF1–CF5 and INTN1 as named stubs. Put no no-connect flags on these stubs. Draw SPI pins with names only; do not attach an MCU, isolator, connector, or assumed power source.
7. Use KiCad no-connect flags only on pins 1, 2 and 44, whose V3 pin rows explicitly say floating. Pin 21 must connect to AGND despite its NC name; pin 30 is proposed to DGND, not no-connect.
8. Keep any future cross-barrier interface outside this unit and do not route metering-domain nets to isolated-side headers.

## Visual-review checklist

- [ ] Count exactly 44 pins; cross-check every number and label to V3 Fig. 3-1 p.15 and handling to Table 3-1 pp.9–14; resolve symbol numbering before any layout.
- [ ] Confirm only pins 1, 2 and 44 are no-connects; pin 21 is AGND, pin 30 is DGND by proposal, and pins 4–19, 22–26, 31 remain named unconnected stubs.
- [ ] Verify no 5 V rail, no analog-input rail ties, and no accidental MCU/header connection to SPI or any mains-referenced net.
- [ ] Check the 10 Ω AVCC proposal, rail constraints, local decoupling destinations, and separate AGND/DGND labels; do not imply a ground join.
- [ ] Check that PM=0/DGND and RB=DGND are marked proposals, RSTN remains unresolved, and SCSN has no undocumented pull-up.
- [ ] Check crystal annotations/calculation are labeled conditional inference and open; no external 10 MΩ resistor, no asserted finished 15 pF load.
- [ ] Confirm VO has only its local decoupling and no load; confirm no isolation/safety or manufacturing approval is implied.

## Open items by blocker

### Blocks drawing (complete implementation)

- **Supply decision/clarification:** approve the 3.3 V-only proposal and reconcile the pin-row 5 V text against the p.6 and p.32 limits (V3 pp.6, 10, 12–13, 32–33; see O1 in [rn8302b-afe-core.md](rn8302b-afe-core.md)). Until then, rail implementation and 10 Ω link suitability are not closed.
- **Ground joining:** choose whether/how/where AGND and DGND join; keep separate until decided.
- **Reset and SPI defaults:** decide RSTN direct-supply tie versus 1 kΩ pull-up plus external drive and sink-capable driver; establish reset voltage/timing evidence. Decide whether V3 SCSN needs an external pull-up. No V3-specific answer is present in this source (pp.12–13, 32; O4–O5).
- **Crystal:** resolve Cxi/Cxo interpretation, effective load and stray capacitance, then choose crystal/caps (pp.13, 20–21, 31; O9). Confirm the exact crystal and external clock alternative if crystal mode is not used (O7).
- **Analog front end:** all 14 analog inputs remain stubs. Sensing topology, values, and connection to the measured system are intentionally out of scope and block a complete metering schematic.
- **Exact IC identity:** choose orderable code and confirm pin/package relationship; block a final authoritative symbol assignment (TP-D02).

### Blocks PCB order

- Exact RN8302B orderable MPN/suffix and manufacturer package drawing/pin map tied to it (TP-D02); no orderable code is established here.
- MPN, footprint/package, ratings, tolerances and sourcing evidence for every passive and crystal in the parts list.
- Human approval of supply voltage/current/source and AVCC link implementation; required rail and capacitor ratings cannot be finalized while the source/range decision remains open.
- AGND/DGND joining decision and selected reset/clock parts before layout/BOM release. No footprint, isolation spacing, or safety distance is specified by this package.

### Blocks firmware

- MCU selection and pin allocation (TP-D03); metering-host protocol, cross-barrier signals/isolation implementation and firmware-side interface (TP-D05), plus power architecture (TP-D06).
- V3-specific SPI frame format, timing, reset/startup requirements, SCSN pull-up/default behavior, and logic-level compatibility. V3 p.13 identifies SPI pins and p.32 gives partial interface values, but does not define a complete SPI protocol; do not import older-manual behavior (O2–O5).
- Decide whether firmware relies on PM's EMM default or explicitly changes operating mode; verify supported mode/reset transitions for V3 (PM facts pp.13–14; further behavior open).
- Define use/configuration and MCU handling for INTN1 and CF1–CF5; pins are only named stubs here. Decide whether crystal mode or external clock is used and confirm clock requirements (O7).

## Decision status and checks

- Pin identity/handling: recorded against the provided V3 Rev1.5 PDF, pp.9–15; pinout Fig. 3-1 checked visually on p.15. The operator separately checked the pin labels/numbers specified in the task; this package's remaining handling instructions were re-checked against pp.9–14.
- Package/design choices: `OPEN` / `PROPOSAL` as marked; no human design approval is claimed.
- ERC, DRC, hardware, firmware, safety, and manufacturing checks: **NOT_ASSESSED**. No KiCad artifacts were created; no safety or compliance assessment was performed.
- Relationship to [rn8302b-afe-core.md](rn8302b-afe-core.md): the existing record supports the V3 pin mapping, source identity and OPEN findings. Its earlier table marked CF1–CF5/INTN1 as `SUPPORTED` for its proposed net labels; this package intentionally marks their **off-chip assignments OPEN** and keeps them as named stubs, as requested. Its O9 notes previously reported the V3 15 pF facts without calculating their relationship; this package adds the requested explicitly conditional inference without changing those source facts. No other pin-handling conflict was identified. The existing record's older-manual comparisons were not used as V3 design facts here.
