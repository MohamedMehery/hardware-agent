> **SUPERSEDED — historical record only:** ATM90E36A work is stopped and Renergy RN8302B
> is now the confirmed metering IC (exact variant/order code `OPEN`). This package
> (including both CSVs) is kept unchanged as a historical record only; its ATM90E36A
> unit and pin allocations are not current product decisions. Current decisions are in
> [decisions.md](../three-phase-protection/decisions.md).

# M3 LV authoring benchmark — AFE digital core

**Status: DRAFT — OPEN; HUMAN_APPROVAL_REQUIRED for review only.**

**Benchmark date:** 2026-12-18

**Scope:** a paper connection-table benchmark for the manual-KiCad versus
SKiDL experiment. This is not a schematic, an approved product architecture,
a reviewed BOM, or a manufacturing release.

The candidate parts below are fixed for this experiment only. They do not
select a product AFE, MCU, isolation/power architecture, or any other product
decision. **D1, D4, and D7 remain OPEN.** Those decision labels are not
defined in this checkout, so this benchmark does not redefine or close them.
`docs/requirements.md` and `docs/assumptions.md` remain product-level templates;
the requirements here are experiment-local `M3-LV-*` requirements.

**Requested unit boundary: the AFE core.** The unit this benchmark was asked
to produce is the ATM90E36A digital core — the device with its 16.384 MHz
crystal and decoupling. The STM32 interface allocation, the two quad digital
isolators, and `stm32-pin-budget.csv` are **exploratory benchmark proposals
carried alongside that boundary**, so that the AFE's digital interface could be
exercised end to end on paper. They are not requirements of the requested
AFE-core unit, and they do not close the human-open MCU or isolation decisions:
final MCU part, isolator channel direction and count, default output states,
and the isolated supply all remain OPEN.

## 1. Unit purpose and benchmark requirements

The unit is the low-voltage digital core of an energy-metering AFE. To give
that core a reviewable interface, the benchmark additionally carries an
exploratory isolated interface to an STM32; the MCU, the isolators, and the
pin budget are benchmark scaffolding for this experiment, not part of the
requested AFE-core boundary. The unit deliberately excludes mains,
current/voltage sensors, protection functions, firmware behavior, PCB layout,
and product certification.

| ID | Experiment-local requirement | Review method |
|---|---|---|
| M3-LV-001 | Provide a 3.3 V AFE digital-core connection package with a 16.384 MHz crystal and explicit decoupling. | Connection-table and manufacturer-source review. |
| M3-LV-002 | Transport the four-wire SPI slave interface across isolation: MCU MOSI/SCK/CS to AFE SDI/SCLK/CS, and AFE SDO to MCU MISO. | Netlist comparison and visual pin review. |
| M3-LV-003 | Transport IRQ0 and IRQ1 to STM32 GPIO inputs; provide isolated reset and DMA-control channels for the benchmark. | Pin/channel review; event and firmware behavior remain open. |
| M3-LV-004 | Allocate the STM32F103C8T6 LQFP48 interface pins without conflicts and reserve SWD pins. | `stm32-pin-budget.csv` review. |
| M3-LV-005 | Use the same unit and connection table for manual entry and one code-generated candidate; record authoring time, findings, one change/regeneration, and human-edit behavior. | Local A/B experiment record; currently NOT_ASSESSED. |

These are benchmark requirements, not testable product requirements and not a
claim that the AFE can meter without its analog front end. `M3-LV-002` to
`M3-LV-004` are exercised through exploratory MCU and isolator proposals; they
do not close those decisions, and the AFE-core unit stands on `M3-LV-001`.

## 2. Operating boundary

- Two nominal 3.3 V domains are proposed: `VCC_SYS_3V3`/`GND_SYS` for the MCU
  side and `VCC_AFE_3V3_ISO`/`GND_AFE_ISO` for the AFE side. **The two grounds
  must not be tied together in this benchmark.** The isolated supply source,
  tolerance, and power sequencing are OPEN.
- The AFE analog input pins, pulse outputs, zero-crossing outputs, and
  WarnOut are left unconnected. No metering accuracy, event detection,
  personnel protection, or regulatory claim is made.
- The STM32 is a pin-budget reference. Its supply, VDDA/VBAT, reset, boot,
  oscillator, decoupling, and debug-header circuitry are outside this fixed
  unit and are OPEN. Consequently, this package is not a buildable board.
- `NO_CONNECT` in the CSV means an intentional no-connect instruction, **not**
  a shared electrical net. `OPEN` means that the affected decision is not
  established.

## 3. Fixed candidate part set

Exact manufacturer part numbers are listed only where a manufacturer page or
datasheet was accessible. All candidates remain subject to human review.

| Ref | Candidate MPN or value | Qty | Role and evidence status |
|---|---|---:|---|
| U1 | `ATM90E36A-AU-R` | 1 | AFE, TQFP48. MPN/package: Supported by S1; benchmark candidate only. |
| U2 | `STM32F103C8T6TR` | 1 | MCU, LQFP48. MPN/package: Supported by S3/S4; pin-budget reference only. |
| U3 | `ADuM1401ARWZ` | 1 | 3/1 quad digital isolator, 16-lead SOIC wide. Direction/package: Supported by S5/S6. |
| U4 | `ADuM1402ARWZ` | 1 | 2/2 quad digital isolator, 16-lead SOIC wide. Direction/package: Supported by S5/S7. |
| Y1 | 16.384 MHz crystal | 1 | Frequency: Supported by S2. Exact MPN, load specification, tolerance, and footprint: OPEN. |
| C1, C3, C6, C8–C15 | 100 nF capacitors | 11 | Values are proposals from S2/S5 recommendations. MPN, voltage rating, dielectric, package, and footprint: OPEN. |
| C2, C4, C5 | 10 µF capacitors | 3 | Values are proposals from S2 recommendations. MPN, voltage rating, dielectric, package, and footprint: OPEN. |
| C7 | 1 nF capacitor | 1 | Vref bypass proposal from S2. MPN, voltage rating, package, and footprint: OPEN. |

No STM32 support-circuit passives or connectors are included in this fixed set.
S8 gives `ADuM1401ARWZ` a 1 Mbps maximum data rate and a 500 kHz guide for
drop-in full-duplex SPI, while noting that clock, pulse-width, propagation,
trace, and slave delays must be reviewed. The experiment proposes a 100 kHz
SPI clock (at most 100 kbit/s per data line with one bit per clock), below
that guide, but **AFE SPI timing, SPI mode, and the complete isolated waveform
remain OPEN**. The isolator rating alone does not approve the interface.

## 4. Isolated channel allocation

For both isolators, side 1 is the system/MCU side and side 2 is the AFE side.
Physical pin numbers and the complete pin-to-net table are in
`connection-table.csv`.

| Isolator | System-side connections | AFE-side connections |
|---|---|---|
| U3, ADuM1401 (3/1) | VIA=MCU_MOSI_SYS; VIB=MCU_SCK_SYS; VIC=MCU_CS_SYS; VOD=MCU_MISO_SYS | VOA=AFE_SDI_ISO; VOB=AFE_SCLK_ISO; VOC=AFE_CS_ISO; VID=AFE_SDO_ISO |
| U4, ADuM1402 (2/2) | VIA=MCU_AFE_RESET_SYS; VIB=MCU_DMA_CTRL_SYS; VOC=MCU_IRQ0_SYS; VOD=MCU_IRQ1_SYS | VOA=AFE_RESET_ISO; VOB=AFE_DMA_CTRL_ISO; VIC=AFE_IRQ0_ISO; VID=AFE_IRQ1_ISO |

All eight isolator data channels are assigned; no channel input is left
floating. VE1 and VE2 are proposed to be tied high to their respective local
supplies, subject to the output-enable and power-sequence review in S5.

The AFE is proposed for Normal mode (`PM1:PM0 = 11`) with `TEST` grounded.
PB9 drives DMA_CTRL low for SPI slave mode, and PB8 drives the active-low AFE
reset through U4. S2 Table 1 permits a direct MCU reset output, but also gives
an RC/pull-up alternative (10 kΩ to VDD and 0.1 µF to ground); those components
are not in this fixed set. S2 §3.3.1 says pulses shorter than 2 µs cannot reset
the AFE, and Table 3 requires the Reset input to be at VDD33 in Idle mode.
Because S2 Table 1 also permits direct MCU control of this pin, a low reset
output is a mode-dependent constraint rather than an inherent contradiction:
Table 3 requires Reset high in Idle, while the other operating modes and the
transitions into and out of Idle remain OPEN. Idle entry and reset behaviour
need a design decision and human review before schematic approval. Reset
topology, filtering, pulse width, power-on defaults, and sequencing remain
OPEN. IRQ transport does not establish IRQ event mapping or
firmware behavior.

## 5. STM32 pin budget

The LQFP48 package has 48 pins: 9 supply/ground pins, 2 dedicated
NRST/BOOT0 pins, and 37 GPIO pins. The benchmark allocates:

- **8 interface GPIO:** SPI2 on PB12/PB13/PB14/PB15 (physical pins 25/26/27/28),
  IRQ0 on PA8 (pin 29), IRQ1 on PA9 (pin 30), reset on PB8 (pin 45), and
  DMA_CTRL on PB9 (pin 46).
- **2 reserved SWD GPIO:** PA13/SWDIO (pin 34) and PA14/SWCLK (pin 37).
- **27 unallocated GPIO:** these are not all safe to tie to ground; boot and
  oscillator pins need individual review. The full allocation is in
  `stm32-pin-budget.csv`.

Thus the interface uses 8 GPIO and reserves 2 more, leaving 27 GPIO
unallocated in this unit. This is a pin-count result, not a firmware or
alternate-function approval. It is exploratory benchmark scaffolding:
`STM32F103C8T6TR` is a placeholder used to exercise the AFE interface, and this
budget closes neither the human-open MCU decision nor the isolation decision.
The arithmetic is `48 = 9 supply/ground + 2
dedicated control + 37 GPIO`, and `37 = 8 interface + 2 SWD + 27 unallocated`.

### Schematic-entry and visual-review steps

These are proposed steps for the human local review, not steps already
performed:

1. Review the cited pin maps and resolve any open item that affects the paper
   entry. Enter U1, U3, and U4 from their manufacturer physical pin numbers;
   enter only the U2 interface/debug pins listed in the connection table.
2. Use individual KiCad no-connect flags for intentional unconnected pins.
   Do not turn the CSV's `NO_CONNECT` marker into one shared net. Leave U2
   support pins unresolved rather than silently grounding them.
3. Place Y1 and C1–C15 with their proposed values and generic terminals until
   exact footprints are selected. Check U1 TQFP48, U2 LQFP48, and U3/U4
   SOIC-wide pin 1 orientation and VE1/VE2 positions against the sources.
4. Visually trace every isolated channel in both directions. Confirm that
   `GND_SYS` and `GND_AFE_ISO` are not connected, that VE1/VE2 have the proposed
   local high level, and that each decoupling capacitor returns to the correct
   domain ground. Resolve the reset/Idle finding before treating PB8/U4 as a
   valid reset connection.
5. Compare the entered schematic with `connection-table.csv` and the U2 budget.
   Record symbol-pin, manufacturer-package, and footprint-pad findings. A
   netlist match or ERC result checks representation only; it does not prove
   the electrical proposal or authorize hardware use.

For the proposed 100 kHz SPI clock, the data-line rate is at most 100 kbit/s
with one data bit per SCLK cycle. S8's 500 kHz full-duplex guide is a starting
point, not an AFE timing approval. A complete review must include the
uninspected AFE §7.3.1 timing, SPI mode, propagation delays, trace delays, and
an end-to-end waveform check.

## 6. Findings and pending review

The following items block a buildable schematic or hardware test, but not the
paper authoring experiment:

- **OPEN:** D1/D4/D7 and all product requirements, markets, mechanical,
  production, safety, and certification decisions.
- **OPEN:** isolated supply implementation, supply tolerance, power sequencing,
  and confirmation that no system/AFE ground connection is made.
- **OPEN:** Y1 exact MPN, load capacitance, tolerance, and footprint; passive
  MPNs, ratings, packages, and footprints; KiCad symbol/package/footprint
  mapping for every selected part.
- **OPEN:** STM32 power/VDDA/VBAT decoupling, NRST, BOOT0/BOOT1, HSE/LSE,
  and SWD header. These are outside the fixed unit.
- **OPEN:** SPI clock/mode and AFE §7.3.1 timing; isolator propagation and
  output-enable behavior during power transitions.
- **MODE-DEPENDENT CONSTRAINT (not an inherent conflict):** S2 Table 1 (p.9)
  permits the Reset pin to "directly connect to one output pin from
  microcontroller (MCU)", while S2 Table 3 (p.21) requires the Reset input to
  be at VDD33 **in Idle mode**. Both statements hold: the requirement is
  conditional on the AFE's operating mode, not on the reset topology. That
  Table 3 reading is Arena's parse of the datasheet text; no operator Table 3
  Reset-in-Idle check has been performed on the hashed local copy. Table 3
  therefore requires Reset high in Idle, so a low PB8 output would be
  non-compliant in Idle; the other modes and the transitions into and out of
  Idle remain OPEN. Idle entry and reset behaviour still need a design decision
  and human review before schematic approval. Candidate directions — **none of
  them verified, approved, or tested here** — are: MCU-driven reset with
  Idle-entry sequencing; the Table 1 RC/pull-up network (10 kΩ to VDD, 0.1 µF
  to ground) with the MCU driving into it; or the §3.3.3 software reset
  register. Which of these is workable is an open review question, not a
  solved one. S2 Table 1's RC/pull-up alternative is not included in the fixed
  passive set.
- **S2 IDENTITY — artifact revision identified (46004B); pin-map provenance
  still UNRESOLVED.** Arena could not retrieve the PDF bytes (outbound fetches
  from the sandbox are blocked), so the operator downloaded the file locally,
  hashed it, and extracted text from that local copy with pypdf. The earlier
  `SOURCE IDENTITY UNRESOLVED` status is now only **partly** cleared: the
  printed revision of the hashed artifact is identified, while the link between
  that artifact and the text this package's pin facts came from is not.
  (a) **Operator-extracted facts for this exact downloaded artifact**, recorded
  verbatim: URL
  `https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-46004-SE-M90E36A-Datasheet.pdf`;
  **SHA-256 `9AEDF3545327238A0F920005BECA4AA7EA4601D8BD7A9CD28559260AD94F8FDA`**
  (Windows PowerShell `Get-FileHash -Algorithm SHA256`);
  **size 1,016,424 bytes**; **downloaded 2026-12-19 12:20:00 UTC**
  (`Invoke-WebRequest`); **pypdf page count 87**.
  (b) **Three distinct identifiers for that artifact, kept separate.** They are
  not interchangeable and none of them stands in for another:
  1. **PDF metadata title** (pypdf): `Atmel-46004A-SE-M90E36A-Datasheet.book`.
     A document-internal metadata string carried over from the authoring
     toolchain. It is **not** the printed identifier, it does **not** establish
     the printed revision of this file, and it is not evidence that the file is
     revision A. It is recorded here only because it exists in the artifact.
  2. **Printed footer identifier** (pypdf text extraction of the page footer):
     `Atmel-46004B-SE-M90E36A-Datasheet_021215`.
  3. **Page 86 revision history** (pypdf text extraction), verbatim:
     - `46004A 05/22/2014 Initial document release in Atmel.`
     - `46004B 02/12/2015 Changed from Preliminary Datasheet to Datasheet.`
  (c) **What (b) settles.** The printed footer of the hashed download reads
  46004B, and page 86 of that same file documents 46004B as a released revision
  dated 02/12/2015. On the operator's extraction, the artifact identified in (a)
  is therefore **revision 46004B**, and 46004A (05/22/2014) is its predecessor,
  not a competing identity for it. This is the operator's extraction of the
  local copy; Arena did not open that file and does not certify the extraction.
  (d) **This is not a conflict between two PDFs.** The metadata title in (b)(1)
  and the footer in (b)(2) come from **the same 87-page file**; a stale
  book-file name in metadata alongside an updated printed footer is ordinary
  document-production residue, not evidence of two competing documents. No
  second PDF is involved, and none of this is recorded as a revision conflict.
  Equally, (b)(1) does **not** establish the printed revision — (b)(2) and
  (b)(3) do that — and (b)(2) does **not** establish that the bytes Arena parsed
  earlier were these bytes.
  (e) **Provenance of the pin map — unchanged and still unresolved.** Arena's
  earlier parsed text **cannot be tied to this SHA-256**: Arena never held the
  file, so the digest attests to the operator's download only and says nothing
  about the provenance of the text Arena parsed. The pin map therefore remains
  based on **Arena-parsed text only** until someone checks the relevant pages of
  the hashed local copy — Table 1 pin description (pp.8–10) and Table 3 (p.21).
  Because of that, the pin map is still not called source-approved.
  (f) **Checks that have not been performed.** No operator **Table 1 pin
  spot-check** has been carried out — no pin list and no per-pin results exist,
  so **no pin verification is recorded**. No operator **Table 3 Reset-in-Idle
  check** has been carried out either, so the statement that Table 3 requires
  Reset at VDD33 in Idle remains Arena's reading of the datasheet text alone and
  is **unverified against the hashed copy**. Both checks stay open.
  The hashed operator download is the **reference artifact** for any future
  check. `connection-table.csv` keeps its per-row `revision OPEN` notes for
  exactly this reason: those rows have not been checked against the hashed copy,
  and this task did not edit the CSV. §7.3.1 SPI timing and §7.4 POR timing
  also remain OPEN.
- **OPEN:** AFE DMA_CTRL power-on default, IRQ event mapping, EXTI selection,
  and firmware initialization.
- **OPEN:** additional isolator bypass/layout review, including the pin-pair
  placements called out in S5. C8–C15 are proposals, not a layout approval.
- **NOT_ASSESSED:** schematic ERC, PCB DRC, netlist comparison, hardware test,
  and all product-level verification.

## 7. Manual-versus-SKiDL experiment record

The common inputs for both paths are this README, `connection-table.csv`, and
`stm32-pin-budget.csv`. No schematic or PCB file has been created or modified.

| Measurement | Manual KiCad (A) | SKiDL candidate (B) |
|---|---|---|
| Time to produce a reviewable unit | NOT_ASSESSED | NOT_ASSESSED |
| Human review and correction time | NOT_ASSESSED | NOT_ASSESSED |
| Connectivity and symbol/pin/footprint findings | NOT_ASSESSED | NOT_ASSESSED |
| One design change and regeneration result | NOT_ASSESSED | NOT_ASSESSED |
| Repeated-generation stability and diff behavior | Not applicable | NOT_ASSESSED |
| Whether human edits survive regeneration | Not applicable | NOT_ASSESSED |
| Human backend decision | NOT_ASSESSED | NOT_ASSESSED |

**Environment check in this Arena sandbox:** Python 3.11.2 is available;
`kicad-cli` and `skidl` were not found on `PATH`. Therefore neither authoring
path was run and no timing or regeneration result is claimed. The repository's
rule against directly creating or editing KiCad files also remains in force.

A local reviewer should run both paths against the same inputs, record actual
timestamps and findings, make one explicitly recorded design change, regenerate
B twice, compare diffs, and test whether a human edit survives regeneration.
The result must remain a human decision; it does not select a permanent backend.

## 8. Decision status and check results

- **PASS_WITH_EVIDENCE — representation checks only:** local Python checks on
  2026-12-18 confirmed 122 connection rows, complete U1/U3/U4 physical-pin
  coverage, a 48-row STM32 budget, and all 16 proposed isolated channel
  endpoint pairs. Custom whitespace checks passed. These checks do not validate
  the electrical design or source revision.
- **PASS_WITH_EVIDENCE — existing repository tooling only:**
  `python -m unittest discover -s tests -p "test_bom_validator.py" -v`
  ran 7 tests successfully. No repository code or tests were changed, and this
  is not a KiCad or circuit validation result.
- **NOT_ASSESSED:** manual KiCad entry, SKiDL/code generation, authoring and
  review timings, design-change/regeneration results, human-edit survival,
  schematic ERC, PCB DRC, netlist comparison, hardware test, and product-level
  verification.
- **HUMAN_APPROVAL_REQUIRED:** the candidate part set and paper connection
  package are ready for human review, subject to the OPEN items and the
  mode-dependent reset constraint above. They are not approved for fabrication
  or hardware use.

## 9. Sources inspected

All web sources were checked on 2026-12-18, except S2, whose document identity
and section coverage were re-checked on 2026-12-19. Source labels in the CSV
refer to this table. A source supports only the facts and sections listed here.

| ID | Source and revision | Sections/facts used |
|---|---|---|
| S1 | Microchip, [ATM90E36A product page](https://www.microchip.com/en-us/product/atm90e36a), web page | Catalog part `ATM90E36A-AU-R`, 48-pin TQFP; product identity. |
| S2 | Microchip, [Atmel-46004-SE-M90E36A datasheet PDF](https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-46004-SE-M90E36A-Datasheet.pdf) — the link labelled "ATM90E36A - Complete Datasheet" on the S1 product page. **Operator-extracted facts for this exact downloaded artifact:** SHA-256 `9AEDF3545327238A0F920005BECA4AA7EA4601D8BD7A9CD28559260AD94F8FDA`, 1,016,424 bytes, downloaded 2026-12-19 12:20:00 UTC (`Invoke-WebRequest` + `Get-FileHash`), pypdf page count **87**. **Revision of this artifact: 46004B.** Printed footer extracted by pypdf: `Atmel-46004B-SE-M90E36A-Datasheet_021215`. Page 86 extracted by pypdf: `46004A 05/22/2014 Initial document release in Atmel.` / `46004B 02/12/2015 Changed from Preliminary Datasheet to Datasheet.` **Raw metadata title (pypdf), not the printed identifier:** `Atmel-46004A-SE-M90E36A-Datasheet.book` — a document-internal book-file name from the same 87-page file; it does not establish the printed revision and is not recorded as a second PDF or as a revision conflict. **Pin map provenance — UNRESOLVED:** Arena's parsed text cannot be tied to this SHA-256, so the pin map remains based on Arena-parsed text only until the relevant pages of the hashed copy are checked (Table 1 pp.8–10, Table 3 p.21). **Not performed:** operator Table 1 pin spot-check; operator Table 3 Reset-in-Idle check — both remain unverified. See §6 for what remains open. | Features p.1; §1–2 pin assignment and Table 1 pin description (pp.8–10); §3.1–3.3 power/clock/reset (p.11); §3.7 power modes incl. Table 2 (p.19) and Table 3 (p.21); §4 SPI/DMA (pp.26–30). §7.3.1 SPI timing (p.78) and §7.4 POR timing (p.80) are beyond the accessible parse depth and remain OPEN. The revision-history page (p.86) was not read by Arena; its content in this row comes from the operator's pypdf extraction of the hashed copy, not from Arena's parse. |
| S3 | STMicroelectronics, [STM32F103x8/xB datasheet DS5319 Rev. 20](https://www.st.com/resource/en/datasheet/stm32f103c8.pdf), July 2025 | Figure 8 LQFP48 pinout; Table 5 pin definitions/SPI2 alternate functions; §2.3.7 clocks, §2.3.18 SPI, §2.3.24 debug. |
| S4 | STMicroelectronics, [STM32F103C8 product page](https://www.st.com/en/microcontrollers-microprocessors/stm32f103c8.html), web page | `STM32F103C8T6TR`, LQFP48 package, 37 GPIO; exact orderable part. |
| S5 | Analog Devices, [ADuM1400/ADuM1401/ADuM1402 datasheet Rev. M](https://www.analog.com/media/en/technical-documentation/data-sheets/adum1400_1401_1402.pdf), revision history 2/2025 | Figures 5–7 and Tables 16–18 pin configurations; Table 12 recommended operating conditions; Table 15 output-enable truth table; PC Board Layout/Figure 17 bypass guidance. |
| S6 | Analog Devices, [ADuM1401 product page](https://www.analog.com/en/products/adum1401.html), web page | 3/1 channel directionality, production status, and `ADUM1401ARWZ` part model. |
| S7 | Analog Devices, [ADuM1402 product page](https://www.analog.com/en/products/adum1402.html), web page | 2/2 channel directionality, production status, and `ADUM1402ARWZ` part model. |
| S8 | Analog Devices, [AN-1478: Isolated SPI Bus for Distinct System Requirements](https://www.analog.com/en/app-notes/an-1478.html), web page | Clock-rate discussion and Table 1: `ADuM1401ARWZ` 1 Mbps maximum data rate and 500 kHz guide for drop-in full-duplex SPI; not an AFE timing approval. |

## 10. Package files

- `connection-table.csv` — U1/U2 interface/U3/U4 pin-to-net rows, crystal and
  decoupling terminals, with evidence classes, per-row source/revision/date
  metadata, and open items.
- `stm32-pin-budget.csv` — all 48 STM32 LQFP48 pins and their benchmark
  allocation or open status.

Per-row `revision OPEN` notes inside `connection-table.csv` are **retained and
still visible**. §9 (S2) now records the operator-extracted facts for the hashed
download (SHA-256 `9AEDF354…94F8FDA`, 1,016,424 bytes, page count 87,
2026-12-19 12:20:00 UTC): printed footer `Atmel-46004B-…-Datasheet_021215` and
page 86 entries `46004A 05/22/2014` / `46004B 02/12/2015`, so the artifact's
revision is identified as 46004B, and the metadata string
`Atmel-46004A-…-Datasheet.book` is recorded as a document-internal name that does
not establish the printed revision. Both come from the same 87-page file, so
they are **not** a conflict between two PDFs. What stays unresolved is
provenance: Arena's parsed text cannot be tied to this SHA-256, so the pin map
remains Arena-parsed only, and no Table 1 pin spot-check or Table 3
Reset-in-Idle check has been performed. This task did not edit either CSV, so
the per-row `revision OPEN` notes stand until those rows are checked against the
hashed copy.

These two files are paper review aids. Neither is an approved production
netlist, an approved BOM, or a released manufacturing package.
