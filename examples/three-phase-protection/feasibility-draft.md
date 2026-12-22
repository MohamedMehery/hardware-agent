> **SUPERSEDED — AFE comparison content only:** The ATM90E36A, ATM90E32AS, and ADE9000
> AFE comparisons and earlier AFE selection preference in this draft are superseded:
> ATM90E36A work is stopped and Renergy RN8302B is the confirmed metering IC (exact
> variant/order code `OPEN`). See [decisions.md](decisions.md) and
> [board-partition.md](board-partition.md). **Safety, timing, and RCD/personnel-protection
> boundaries still stand** and are not superseded.

# Three-phase protection concept — M2 feasibility case study

**Status: DRAFT — feasibility case study for the framework.**
This is an **M2 initial study**, not an approved product requirements
baseline. It is **not** a schematic, a safety approval, or a manufacturing
release. It is a conditional evaluation of the repository's workflow, using a
user-supplied concept as a case study. It does not replace the generic
templates in `docs/requirements.md` or `docs/assumptions.md`.

The concept is a **proposal**, not a verified design. Nothing here establishes
product suitability, personnel protection, functional safety, regulatory
compliance, or manufacturability.

## Label key

- **USER_PROPOSAL** — supplied by the user; not measured or independently
  verified.
- **VERIFIED_SOURCE_FACT** — read from a cited primary source; source,
  revision, section, and date are recorded in §6.
- **ASSUMPTION** — a working assumption made for this study; not evidence.
- **UNKNOWN** — not established; must be decided or researched.
- **NOT_FOUND_IN_REVIEWED_SECTIONS** — not located in the cited source
  sections actually inspected; this does not prove absence from the complete
  document.
- **NOT_DIRECTLY_VERIFIED** — found only in indexed or secondary text, or in a
  section that was not directly inspected in the cited revision. Recorded as a
  lead, not as evidence; any page number given for it is itself unverified.

Detection-path labels:

- **AFE_EVENT** — a named event/interrupt in the analog front end (AFE).
- **MCU_PROCESSING** — derived by the microcontroller from measurements.
- **ADDITIONAL_HARDWARE** — needs a sensor, driver, or independent device.
- **NOT_ESTABLISHED** — no path identified in this study.

---

## 1. Intent and boundaries

### Working intent (USER_PROPOSAL)

A 3P4W three-phase monitoring and external-contactor control concept for an
Egyptian commercial/light-industrial application, with 50 Hz as a proposed
operating condition, optional single-phase support, fail-safe behavior, and
optional earth-leakage/personnel-protection monitoring. The intent of this
document is to test whether the repository's workflow can structure such a
concept honestly, not to design it.

### Open scope

- Which functions are actually required, and at what performance.
- The exact AFE (ATM90E36A preferred initially; ATM90E32AS and ADE9000 are
  comparison candidates, not approved selections).
- The exact STM32 series and part (OPEN; STM32 is an engineering preference,
  not a selection).
- All thresholds, delays, trip curves, restart policy, and validation methods.
- Whether the product is a PMD, a protection device, or both.

### Non-goals

- **No claim of personnel-protection replacement or certification.** The
  prototype must not be claimed as an RCD or relied upon as a replacement for
  suitable independent protection.
- **No certified accuracy, trip time, touch safety, or standards compliance.**
- **No commercial or economic feasibility analysis.**
- **No mains circuit design, no schematic, no PCB, no firmware.** This is
  documentation only.
- No replacement of the repository's generic requirement/assumption templates
  with product-specific data.

---

## 2. Function-by-function feasibility

The table summarizes the AFE capability comparison. Details and open questions
follow. AFE facts are **VERIFIED_SOURCE_FACT** only where the cited section was
directly inspected; absence of a feature there is
**NOT_FOUND_IN_REVIEWED_SECTIONS**; register-level details that came from
indexed text rather than direct inspection are **NOT_DIRECTLY_VERIFIED** and
are listed under §6.2 (S4, S5).

| Capability | ATM90E36A | ATM90E32AS | ADE9000 |
|---|---|---|---|
| ADC channels | 7 (3 voltage + 4 current incl. neutral) | 6 (3 voltage + 3 current, no neutral) | 7 (3 voltage + 4 current incl. neutral) |
| Sag / under-voltage event | Yes (`SagWarn`, `SysStatus0` b3; enable `SagWnEn`, `FuncEn0` b3) | Yes (`EMMState1`/`EMMIntState1`: `SagPhaseIntST`/`SagPhaseIntEN`) | Yes (dip; `DIP_LVL`, `DIPx`) |
| Over-voltage event | NOT_FOUND_IN_REVIEWED_SECTIONS | Yes (`EMMState0`/`EMMIntState0`) | Yes (swell; `SWELL_LVL`, `SWELLx`) |
| Phase-loss event | Yes (§3.8.3) | Yes (`EMMState1`) | Not established in inspected sections |
| Phase-sequence event | Yes (§3.8.5) | Yes (reverse V/I phase sequence) | Yes (`PHASE SEQ ERROR` in DSP engine) |
| Phase over-current event | NOT_FOUND_IN_REVIEWED_SECTIONS (Detection-mode current comparators exist) | Yes (`EMMState0`/`EMMIntState0`) | **NOT_DIRECTLY_VERIFIED**: overcurrent listed in the DSP engine (Figure 1, p.1); `OILVL`, `STATUS1.OI`, `CONFIG3.OC_EN`, `OISTATUS.OIPHASE` are indexed-text detail only — page number unverified |
| Neutral current | Sampled (`INS`, `IrmsN1`) and computed (`INC`, `IrmsN0`) | Computed only (`INC`); no sampled neutral channel | Sampled neutral channel + vector current sum |
| Neutral overcurrent event | Yes, both sampled and computed (`INOv1`/`INOv0`) | Yes, computed only (`INOv0ST`) | **NOT_DIRECTLY_VERIFIED**: `OIN` neutral overcurrent detail from indexed text only — page number unverified |
| Frequency | Yes | Yes, hi/lo thresholds | Yes, per phase |
| Host interface | SPI + DMA (7-channel raw stream) | SPI only | SPI up to 20 MHz; waveform buffer |
| Interrupt mapping | `IRQ0`←`SysStatus0`, `IRQ1`←`SysStatus1`; enables `FuncEn0`/`FuncEn1` | `IRQ0`←`EMMIntState0`, `IRQ1`←`EMMIntState1`; enables `EMMIntEn0`/`EMMIntEn1` | `IRQ0`/`IRQ1`; per-event mapping via `STATUS0`/`STATUS1`, `EVENT_STATUS`, `MASK0`/`MASK1`, `EVENT_MASK` is **NOT_DIRECTLY_VERIFIED** — register map and interrupts/events sections not inspected (see §3.3) |

### 2.1 Over/under-voltage

- **USER_PROPOSAL:** monitor over- and under-voltage.
- **VERIFIED_SOURCE_FACT:**
  - ATM90E36A: sag event with threshold register `SagTh` and status/enable bits
    (`SagWarn`/`SagWnEn`). No over-voltage event was found in the inspected
    sections (Features p.1; §3.8.2).
  - ATM90E32AS: sag event flagged in `EMMIntState1` (`SagPhaseIntST`) with
    enable `EMMIntEn1` (`SagPhaseIntEN`), §3.7.2.1; over-voltage event flagged
    in `EMMState0`/`EMMIntState0`, §3.7.2.3 (S3, p.19).
  - ADE9000: dip and swell monitors (`DIP_LVL`, `SWELL_LVL`), with `DIPx` and
    `SWELLx` interrupts (Features p.1; Linux kernel IIO event map).
- **Detection path:** AFE_EVENT for sag/dip and (device-dependent) over
  voltage; MCU_PROCESSING for RMS comparisons; ADDITIONAL_HARDWARE only if
  independent supervision is required.
- **Open questions:** which AFE; what "under-voltage" means (sag vs phase
  loss); thresholds, hysteresis, and delays; behavior on single-phase; the
  measurement reference during a voltage anomaly.

### 2.2 Phase loss and phase sequence

- **USER_PROPOSAL:** detect phase loss and phase sequence.
- **VERIFIED_SOURCE_FACT:**
  - ATM90E36A: phase-loss detection (§3.8.3) and phase-sequence error detection
    (§3.8.5).
  - ATM90E32AS: phase loss (§3.7.2.2) and reverse V/I phase sequence
    (§3.7.6).
  - ADE9000: `PHASE SEQ ERROR` listed in the DSP engine (UG-1098 Figure 1).
    A named phase-loss event was not established in the inspected sections.
- **Detection path:** AFE_EVENT.
- **Open questions:** phase-loss vs sag threshold; behavior when only one
  phase remains; whether phase sequence is meaningful for single-phase
  support; whether the event is latched or momentary.

### 2.3 Over-current and current imbalance

- **USER_PROPOSAL:** detect over-current and current imbalance.
- **VERIFIED_SOURCE_FACT:**
  - ATM90E36A: no phase over-current event found in the inspected sections.
    It has a low-power current detector in Detection mode (per-phase
    comparators, §3.7.3) and a Partial Measurement current-RMS mode (§3.7.4),
    but these are not the same as a register over-current event.
  - ATM90E32AS: over-current event flagged in `EMMState0`/`EMMIntState0`
    (§3.7.2.4), threshold `OIth`.
  - ADE9000: overcurrent measurement is listed in the DSP engine (UG-1098
    Figure 1, p.1).
- **NOT_DIRECTLY_VERIFIED (indexed text only — not evidence yet):**
  - ADE9000, UG-1098 "Overcurrent Indication" (Rev. A): the RMS½ current is
    compared with the `OILVL` threshold; the `OI` bit in `STATUS1` is set when
    a phase exceeds it; the `OC_EN[3:0]` bits in `CONFIG3` select which phases
    are monitored; `OIPHASE[3:0]` in `OISTATUS` indicates which channels
    exceeded the threshold. These register names and behaviors were found only
    in indexed text, not by direct inspection of the cited Rev. A section; the
    section's page number (p.42) is **not verified** and remains to be
    confirmed against the PDF (see §6, source S5). These details must not be
    promoted to a source-verified "Yes" until that section is re-inspected.
- **Detection path:** AFE_EVENT where the device provides it; otherwise
  MCU_PROCESSING from per-phase RMS.
- **Open questions:** how "current imbalance" is defined (negative-sequence,
  percentage unbalance, or neutral-residual); whether any AFE exposes it
  directly; whether imbalance should be a trip, an alarm, or only a monitor.

### 2.4 Calculated/measured neutral-current anomaly

- **USER_PROPOSAL:** detect a neutral-current anomaly.
- **VERIFIED_SOURCE_FACT:**
  - ATM90E36A: both a sampled neutral current (`INS`, register `IrmsN1`) and a
    computed neutral current (`INC`, register `IrmsN0`), with separate
    thresholds and status bits (`INOv1`/`INOv0`, `INWarnTh1`/`INWarnTh0`),
    §3.8.4.
  - ATM90E32AS: computed neutral current only (`INC`); no sampled neutral
    channel because it has six ADCs (three voltage, three current), §3.6.4 and
    §3.4.
  - ADE9000: a sampled neutral current channel (`NIRMS`) plus a vector
    current-sum calculation (`ISUMRMS`); UG-1098 p.18, "Neutral Current RMS,
    Vector Current Sum" (see §6, source S5). This is a metering measurement,
    not an RCD function, and must not be presented as one.
- **Detection path:** AFE_EVENT for neutral overcurrent; MCU_PROCESSING for
  comparing sampled vs computed neutral current.
- **Open questions:** what "anomaly" means (overcurrent, sampled/computed
  divergence, or both); CT requirements for a sampled neutral; whether a
  computed-only neutral is acceptable; whether the comparison is valid under
  harmonics and imbalance.

### 2.5 Neutral-loss diagnosis

- **USER_PROPOSAL:** diagnose neutral loss.
- **VERIFIED_SOURCE_FACT:** no built-in "neutral loss" diagnosis was found in
  the inspected sections of any candidate.
- **Detection path:** **NOT_ESTABLISHED** as an AFE event. A candidate
  MCU_PROCESSING path could combine sampled vs computed neutral, voltage
  unbalance, and neutral-to-earth voltage, but that is a proposal requiring
  architecture and validation.
- **Open questions:** definition of neutral loss; behavior when the
  measurement reference or auxiliary power is lost; whether a voltage-output
  sensor or a different reference is needed; false-trip risk.

### 2.6 Residual/earth-leakage monitoring and the separate personnel-protection function

- **USER_PROPOSAL:** residual/earth-leakage monitoring is desired;
  personnel earth-leakage protection is desired **if feasible**.
- **VERIFIED_SOURCE_FACT:** none of the three AFEs provides a residual-current
  (RCD) function or personnel protection. They measure phase and neutral
  currents. A residual current could be derived by MCU_PROCESSING (vector
  sum), but that is **not** an RCD and must not be presented as one.
- **Detection path:** ADDITIONAL_HARDWARE for any personnel-protection
  function (a residual-current sensor plus an independent protection device,
  or a separately verified function); MCU_PROCESSING for monitoring/alarming
  only.
- **Open questions:** whether personnel protection is in scope at all; whether
  it is supplied by an appropriately selected independent protection device
  within the system or developed as a separately verified function; applicable
  product standard and certification path; the prototype must not be claimed
  as an RCD.

### 2.7 Contactor trip and optional contactor feedback

- **USER_PROPOSAL:** external contactor control, fail-safe behavior, optional
  contactor feedback.
- **VERIFIED_SOURCE_FACT:** the AFEs provide interrupt outputs (`IRQ0`/`IRQ1`)
  and energy pulse outputs; none provides a contactor drive or feedback input.
- **Detection path:** ADDITIONAL_HARDWARE (driver/relay/contactor, coil
  supply, feedback contacts); MCU_PROCESSING for trip logic and feedback
  interpretation.
- **Open questions:** fail-safe topology (de-energize-to-trip vs energize-to-
  trip); coil supply source; contact topology and exceptions; whether feedback
  is required; whether feedback can prove all poles opened.

---

## 3. Timing and safety questions

### 3.1 System timing model (proposal)

A proposed chain, not a verified design:

```
fault onset → measurement/detection → decision → driver/relay → external contactor → power contacts open
```

Each arrow has a latency and a failure mode. The AFE event, the MCU decision,
the driver, the contactor coil, and the contactor contacts are separate
elements. A fast AFE event does not by itself establish a fast or safe trip.

### 3.2 Required distinctions

- **Output command vs verified contact opening.** An MCU GPIO, driver output,
  or AFE interrupt is a command. It is not proof that the contactor coil
  energized or that the power contacts opened. Only independent feedback or
  measurement can support that, and even then not necessarily for all poles.
- **Equipment protection vs personnel protection.** Over-current, over-voltage,
  and imbalance functions may protect equipment. They are not personnel
  protection. Personnel protection requires a separate, independently
  validated function and device.
- **Voltage anomaly vs proven neutral-loss diagnosis.** A sag/over-voltage
  event or an RMS excursion is a voltage anomaly. It is not a proven neutral-
  loss diagnosis.
- **Current imbalance vs residual current and an approved RCD function.**
  Phase-current imbalance and residual (earth-leakage) current are different
  quantities. An imbalance calculation is not an RCD function.

### 3.3 Open timing and safety items

- Thresholds, operating conditions, and acceptable nuisance-trip behavior.
- Fault states and restart policy (manual reset, delayed re-close, lockout).
- Validation methods (bench injection, isolated sources, recorded evidence).
- **Per-event IRQ mapping is NOT_DIRECTLY_VERIFIED
  (VERIFY_IN_DATASHEET).** Which AFE event asserts `IRQ0` vs `IRQ1` is not
  established for every event; the ADE9000 Interrupts/EVENT section (UG-1098
  p.60, page unverified) and its register map were beyond the accessible parse
  limit, and the other candidates' register-definition sections were likewise
  not fully captured. The per-event mapping must be confirmed in the datasheet
  before it is relied on.
- **System trip time is not established.** The end-to-end latency from fault
  onset to verified contact opening is unverified and depends on the AFE
  detection, MCU decision, driver, and contactor.
- **Not all faults use a configurable delay.** Protective response and
  permitted delay depend on the function and on applicable requirements. This
  study does not assume a single delay model.

---

## 4. Hardware / firmware responsibilities (possible STM32-based architecture)

STM32 is an **engineering preference only**. No series or part is selected.
The responsibilities below are candidates, not a design.

- **AFE configuration, calibration, and measurement integrity.** Register
  configuration, gain/offset calibration, checksum/diagnostic status, and
  detection of stale or implausible measurements.
- **Normal SPI register interface vs optional AFE DMA streaming.** ATM90E36A
  offers a DMA mode that streams 7-channel ADC raw data; ADE9000 offers a
  waveform buffer; ATM90E32AS is SPI-register only. The choice changes MCU
  load, timing, and firmware complexity.
- **Register scaling and timestamping.** Converting AFE register codes to
  engineering units, and timestamping samples/events for latency and
  sequence-of-events records.
- **Trip logic, watchdog, reset/power-failure, and safe-state analysis.**
  Behavior on MCU reset, AFE reset, brownout, watchdog timeout, and
  loss of auxiliary power. This is where fail-safe claims would have to be
  justified, and none are made here.
- **Contactor command and optional feedback.** Driver interface, command
  latching, feedback debouncing, and mismatch handling.
- **Communication interfaces and test hooks.** For commissioning, trace, and
  test injection. Test hooks must not bypass protection.
- **STM32 DMA/slave compatibility is not established** without a specific MCU,
  AFE clocking, and a timing analysis. The AFE DMA/master mode and the MCU
  SPI slave/DMA capability must be matched explicitly.

---

## 5. Architecture questions — no mains circuit design

This section lists questions only. It does not design a mains circuit.

- **De-energize-to-trip as a proposal.** A de-energize-to-trip contactor needs
  a defined coil supply, contact topology, and exceptions. It is **not** a
  software command that can be relied on during power loss. Three distinct
  things must be separated: (a) removal of the contactor's holding/energizing
  power, (b) an energized trip command (for example a stored-energy or
  power-energized trip mechanism), and (c) verified opening of the main power
  contacts. Only (c) is the protective outcome; (a) and (b) are different
  mechanisms with different dependencies. This study does not select a
  contactor or design a trip circuit.
- **One specified surviving phase + neutral vs any surviving phase.** Which
  auxiliary supply and reference survive a fault or outage is an architecture
  decision with safety consequences.
- **Loss of neutral and loss of measurement reference or power.** These are
  different failure modes and must be separated in the architecture.
- **Current sensor interfaces are not interchangeable by firmware alone.**
  A 5 A CT, a lower-current CT, and a voltage-output sensor have different
  ratios, burdens, bandwidths, and fault behavior. Firmware scaling cannot
  make them equivalent.
- **Residual sensing and channel allocation remain open.** Which AFE channels
  are used for phase, neutral, and any residual measurement is undecided.
- **Isolation channel direction/count, default states, and isolated power**
  require an architecture review before any interface is specified.
- **Contactor feedback does not automatically prove all power contacts
  opened.** A single auxiliary contact is not evidence for all poles.

---

## 6. Standards and evidence

### 6.1 Candidate standards for applicability research only

These are **candidates for research**, not requirements that automatically
apply to this product. Applicability depends on the actual product, market,
and installation, and must be determined by a human.

| Standard | Title / subject | Role in this study |
|---|---|---|
| IEC 61557-12:2018 (Ed. 2.0) | Power metering and monitoring devices (PMD) | **Possible power-monitoring reference only.** Explicitly does not address functional safety or cyber security, and is not applicable to electricity metering equipment complying with IEC 62053. Not proof of personnel-protection or functional-safety compliance. |
| IEC 61008-1:2024 (Ed. 4.0) | Residual current operated circuit-breakers without overcurrent protection (RCCBs) | Candidate for the **independent** personnel-protection device. Described as intended principally for protection against shock hazard. |
| IEC 61009-1:2024 (Ed. 4.0) | RCBOs with integral overcurrent protection | Candidate for a combined independent protection device. |
| IEC 61869 series | Instrument transformers (CTs/VTs) | Candidate for current/voltage sensor applicability. |
| IEC 61000-4-30 | Power quality measurement methods | Candidate for power-quality function definitions. |
| IEC 60364 series | Low-voltage electrical installations | Candidate for installation/interface context. |

No Egyptian national standard or regulatory applicability was established in
this review (**UNKNOWN**). No standard text is reproduced here.

### 6.2 Sources actually inspected (all checked 2026-12-18)

| ID | Source | Revision | Sections inspected |
|---|---|---|---|
| S1 | Microchip ATM90E36A product page — https://www.microchip.com/en-us/product/atm90e36a | "In Production"; parametrics | Product details, features, documentation list |
| S2 | Atmel-46004-SE-M90E36A Datasheet — https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-46004-SE-M90E36A-Datasheet.pdf | Rev. 02-01-2015 | Features (p.1), General Description (p.2), Block Diagram (p.3), Pin Description (p.9), §3.1–3.9 (pp.11–25), §4 SPI/DMA (pp.26–29). **Register definitions (§6) were beyond the accessible parse limit.** |
| S3 | Atmel-46003B-SE-M90E32AS Datasheet — https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/Atmel-46003-SE-M90E32AS-Datasheet.pdf | Rev. 02-01-2015 | Features (p.1), Pin Assignment (p.7), Pin Description (p.8), §3.4 channel mapping (p.11), §3.6.4 neutral current (p.16), §3.7.2 power quality (pp.17–19), incl. §3.7.2.1 sag (`EMMIntState1`/`EMMIntEn1`) and §3.7.2.3–§3.7.2.4 over-voltage/over-current (`EMMState0`/`EMMIntState0`) on p.19; §3.7.5–3.7.6, §3.8 power mode |
| S4 | Analog Devices ADE9000 Data Sheet — https://www.analog.com/media/en/technical-documentation/data-sheets/ADE9000.pdf | Rev. B (product page lists 10/07/2016; PDF revision history lists a 6/2025 Rev. A→B update) | Features (p.1), General Description (p.4), Pin Configuration (p.13), Terminology (p.29), Theory of Operation (p.30). **Register Map (p.44) and Interrupts/Events (p.41) were beyond the accessible parse limit.** |
| S5 | Analog Devices UG-1098 (ADE9000 Technical Reference Manual) — https://www.analog.com/media/en/technical-documentation/user-guides/ADE9000-UG-1098.pdf | Rev. A. Revision history (p.2): 7/2025—Rev. 0 to Rev. A; 3/2017—Revision 0: Initial Version. The 01/03/2018 date on the product page is a listing date, not the revision date. | **Directly inspected:** Revision history (p.2); Scope and Functional Block Diagram (Figure 1, p.1); Measurements (pp.12–30), incl. "Neutral Current RMS, Vector Current Sum" (p.18). **Not directly inspected:** "Overcurrent Indication" — its page number (p.42) is **not verified**; the section text was found only in indexed text, and the PDF parse covered only the first ~30 pages. **Interrupts/EVENT (p.60) and Register Details (p.92) were beyond the accessible parse limit.** |
| S6 | Linux kernel IIO ADE9000/ADE9078 driver documentation — https://docs.kernel.org/iio/ade9000.html | Kernel documentation (accessed 2026-12-18) | Event attribute mapping (`SWELLx`, `DIPx`, `ZXVx`, `ZXIx`); note that ADE9078 lacks dip/swell |
| S7 | IEC 61557-12:2018 — https://webstore.iec.ch/en/publication/30065 | Edition 2.0 (2018-10-22) | Abstract, scope, history. Consolidated Ed. 2.1 (2018+AMD1:2021) and Ed. 3.0 (forecast 2027-06-30) noted. |
| S8 | IEC 61008-1:2024 — https://webstore.iec.ch/en/publication/67980 | Edition 4.0 (2024-11-21) | Abstract, scope |
| S9 | IEC 61009-1:2024 — https://webstore.iec.ch/en/publication/67981 | Edition 4.0 (2024-11-21) | Abstract, scope |

**Not accessed / not established:** the full ADE9000 register map and
interrupts/events sections, the ATM90E36A register-definition section, the
UG-1098 "Overcurrent Indication" page (page number not verified), and any
Egyptian national standard or regulator page. The ADE9000
`OILVL`/`STATUS1.OI`/`CONFIG3.OC_EN`/`OISTATUS.OIPHASE`/`OIN` details are
indexed-text only and are labeled **NOT_DIRECTLY_VERIFIED** in §2.3 and in the
§2 comparison table. No datasheet content, register bit, or value in this
document is invented; where a bit name or section was not captured, it is
marked as such.

---

## 7. Framework evaluation

### 7.1 What the circuit-unit-preparation skill helped with

- Forced a clean split between **Supported**, **Proposal**, and **Unknown**,
  and between user-supplied requirements and verified source facts.
- Provided the `OPEN`/`BLOCKED` vocabulary and the "do not invent" rule, which
  prevented an AFE capability from being assumed.
- Gave a place to record evidence source, revision, section, and date.
- Made the physical-pin vs functional-pin distinction explicit, which matters
  because no part is selected and no footprint is known.

### 7.2 Where it was insufficient for this case

- It is a **single-unit, low-voltage, schematic-entry** skill. This case is
  system-level: multiple units, a timing/safety chain, and a personnel-
  protection boundary.
- It has no structure for **timing/latency**, sequence-of-events, or
  safe-state analysis.
- It does not compare **AFE event capabilities** or register maps.
- It does not address **functional safety vs equipment protection vs
  personnel protection**, or the independent-protection-device boundary.
- It assumes a reviewer can access sources; it does not handle "source not
  accessible" as a first-class outcome.

### 7.3 Capabilities that are NOT IMPLEMENTED

- No AFE register/evidence tooling, no register-map comparison, no timing
  analysis, no functional-safety analysis, no residual-current hardware or
  algorithm, no isolation architecture, no MCU firmware, no hardware tests,
  and no CI for any of the above.
- The repository's implemented tools remain the local ERC/DRC runner, the BOM
  exporter, and the structural BOM validator. None of them assess a protection
  concept.

### 7.4 Smallest next framework improvement or low-voltage experiment

**Documentation improvement (smallest):** add a lightweight "unit timing and
evidence" record to the evidence template, capturing detection path, latency
contributions, check-specific results, and open items, without adding a
schema or tooling.

**Low-voltage experiment (smallest hands-on):** on a bench, with isolated
low-voltage sources and no mains, drive one AFE evaluation board from a
controlled step/change and record the latency from input change to AFE
interrupt and to an MCU output. This would measure detection and decision
latency without any safety claim and without mains. It is an experiment
proposal, not a requirement.

---

## 8. Unresolved questions and decision status

- **AFE selection:** OPEN. ATM90E36A is a preferred initial candidate;
  ATM90E32AS and ADE9000 are comparison candidates. No selection is made.
- **Over-voltage and phase over-current events on ATM90E36A:**
  NOT_FOUND_IN_REVIEWED_SECTIONS (S2, Features and §3.8). This is a
  capability gap for the proposed functions if that device is used.
- **Neutral-loss diagnosis:** NOT_ESTABLISHED.
- **Personnel protection:** OPEN and BLOCKED on a human decision about scope,
  device, and certification path.
- **STM32 part:** OPEN.
- **All thresholds, delays, trip curves, and validation methods:** OPEN.
- **Requirements baseline:** not established. This document is a case study,
  not `docs/requirements.md`.

**Decision status: HUMAN_APPROVAL_REQUIRED** for the concept scope and any
next step. Nothing here is approved, and no manufacturing or compliance claim
is made.
