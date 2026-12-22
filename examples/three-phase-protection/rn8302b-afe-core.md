# RN8302B V3 metering core — verified datasheet findings and pin handling record

**Scope and limits.** Documentation record only. This file records verified facts read from three attached PDFs (primary: `RN830x_RN730x-v3-datasheet.pdf`), plus clearly separated `PROPOSAL` net labels and `OPEN` items for the RN8302B V3 AFE core. It is **not** a schematic, a netlist, a KiCad file, a reviewed BOM, an approved product architecture, a safety review, or a manufacturing release. No hardware test, ERC/DRC run, or qualified safety review was performed or is claimed.

**Relationship to existing registers (not modified by this record):**

- `TP-D01` (`CONFIRMED`: metering IC is Renergy RN8302B) in [decisions.md](decisions.md) is consistent with this record.
- `TP-D02` (exact RN8302B variant/orderable part code and package/pinout tied to that exact code, `OPEN` in [decisions.md](decisions.md)) is **not closed** here: the PDFs support model `RN8302B` in silicon `V3版` (`LQFP44`, 44 pins — V3 PDF pp.4, 8–9, 15, 37), but **no orderable order-code suffix is printed in any of the three PDFs** (human order-code choice and tying pinout to an exact order code remain `OPEN`; V3 PDF §8 `包装信息` on p.40 lists only package types `LQFP32`/`LQFP44`/`LQFP48` packing quantities, not ordering codes).
- All `Proposed net` labels in §2 are candidate net names **on the mains-referenced metering domain side of the RN8302B only**. They do **not** assign MCU pins (`TP-D03` `OPEN`), do **not** connect any RN8302B net across the isolation barrier to the MCU/isolated user side or stacking headers (`TP-D04` `ADOPTED_BASIS` boundary in [board-partition.md](board-partition.md) and [decisions.md](decisions.md)), and do **not** select barrier isolators/link specifics (`TP-D05` `OPEN`) or system power architecture/sources (`TP-D06` `OPEN`). Qualified safety review of `TP-D04` remains pending per `decisions.md`.

**Page-citation convention:**

- In §2 (44-pin table) and §3 (V3 decoupling/crystal/reset notes), bare numbers in `Page` and `p.`/`pp.` refer to **original PDF page numbers of `RN830x_RN730x-v3-datasheet.pdf` ("V3 PDF")**. PDF page N equals the printed footer `第N 页` on all 40 pages (verified programmatically with 0 mismatches).
- Page references to the other two PDFs always carry the explicit prefix **`SecA`** (`RN8302B-datasheet.pdf`) or **`SecB`** (`RN8302B-user-manual.pdf`), using **that file's** own PDF page numbers (`SecA` printed `第 N 页` = PDF page 1–78; `SecB` printed `Page N` = PDF page 1–96; both verified with 0 mismatches). SecA and SecB facts are for contrast/background only — they are **not** V3-silicon specs.

**Table `Status` labels (local to this record only — not the `TP-D*` decision statuses or blueprint V&V statuses):**

- `SUPPORTED`: pin number, name, and handling are directly stated in the V3 PDF on the cited page(s), and `Proposed net` adds no circuit selection beyond that stated handling. (The net-label strings themselves are candidate labels for a future pin-to-net review, not literal net names printed in the PDF.)
- `PROPOSAL`: pin number/name/handling are supported on the cited page(s), but the proposed net selects one option among alternatives in the datasheet (e.g., pull-up vs ground strap, crystal mode vs external clock, tie option for a reserved/NC pin) or a 3.3 V nominal rail for pins whose handling conflicts with the electrical table (O1). These selections are proposals, not supported facts of a human decision.
- `OPEN`: connection is deliberately unassigned and must not be treated as fixed. Applies to **all 14 analog sampling input pins** — no sensing circuit and no no-connect (`NC`/floating) instruction is proposed for them.

---

## 1. PDF identity record (SHA-256, page count, printed revision)

Computed by reading the three PDF files directly on 2026-12-22 (UTC). All three are readable, not encrypted, and have `RA0802 简化版规格书` in PDF **metadata** `/Title` — that metadata title is **unrelated** to every printed cover title and was not used as a document title.

| PDF filename (label) | SHA-256 | PDF page count | Printed document title (that PDF's page) | Printed revision (that PDF's page) | Printed date info (that PDF's page) |
|---|---|---|---|---|---|
| `RN830x_RN730x-v3-datasheet.pdf` (**V3 PDF**, primary) | `e1743f6e34ac1230f5898ee38159cfcfd7c943ed5d514f513b146681afc3b5df` | **40** | `RN830x_RN730x V3 版数据手册` (cover lines `RN830x_RN730x V3 版` / `数据手册` on V3 PDF **p.1**; running header `RN830x_RN730x V3版数据手册` on **pp.1–40**) | **`Rev1.5`** — cover title block on **p.1** and footer on all pages (**pp.1–40**) | **No date on cover p.1** (verified visually and in text). `修订记录` table on **p.2**: latest row `Rev1.5` release date (`发布日期`) **`2024-2-2`**; first row `V1.0` `2023-4-24` (**p.2**) |
| `RN8302B-datasheet.pdf` (**SecA**) | `fc129ee03013bb655141ab75800be5b4b5d9817e3c615a36ca776dee4093162f` | **78** | **`RN8302B 用户手册`** (RN8302B **User Manual** in Chinese — filename says `datasheet` but cover prints user manual), header `三相多功能防窃电计量芯片` / `RN8302B` (**SecA p.1**) | **`版本：V4.0`** on cover (**SecA p.1**) and footer **`版本4.0`** on all pages (**SecA pp.1–78**) | **No date on cover** (**SecA p.1**). Latest revision block `V4.0 修订说明` date **`2022-02-14`** (**SecA p.4**); dated revision entries appear from **SecA p.3** (`2015-2-15` on **SecA p.3**; `2017-5-27` through `2022-02-14` in `V3.4`–`V4.0` blocks on **SecA p.4**), whereas `V2.0`–`V3.1` blocks on **SecA p.2** print no dates |
| `RN8302B-user-manual.pdf` (**SecB**) | `c08d0d5e8d1362a0d3ed79ce0e04476c2cc91c6b7d283f5bd4a11bca22251971` | **96** | **`RN8302B USER MANUAL`** (English; cover brand `Renergy`, running header `Three-phase Anti-tampering Multifuction Electircal Energy Meter IC` with printed typos `Multifuction Electircal` — **SecB p.1**) | **`Version: 1.1`** on cover (**SecB p.1**) and footer **`Rev.1.1`** on all pages (**SecB pp.1–96**) | **`Date: 2019-08-09`** on cover (**SecB p.1**). **No revision-history section/table anywhere in the 96 pages** (`CONTENTS` on **SecB p.2** has none) |

**Why SecA and SecB are kept separate from V3 silicon specs:**

- Both predate V3 PDF's first revision date: SecA's latest revision block is dated `2022-02-14` (**SecA p.4**), SecB is dated `2019-08-09` (**SecB p.1**), whereas V3 PDF's revision history starts at `V1.0` `2023-4-24` (**p.2**) and marks V3 silicon via top-mark lot-code 7th character `C` (**p.37**, added by `Rev1.4` `2023-8-31` note `增加V3 版标识` on **p.2**).
- Concrete pre-V3 hardware specs in them:
  - Pin 22 is `CTT` in SecA Table 1-1 (`输出` type, description cell `保留` on **SecA p.9**, pinout label `CTT` on **SecA p.8**) and `CTT` with secondary-side CT open/short-circuit description on **SecB p.6**, with only four CF pins `CF4,CF3,CF2,CF1` on pins 23–26 (**SecA p.9**, **SecB p.6**). V3 gives pin 22 `CF5` and `CF 数` = `5` for RN8302B (**p.12**, **p.8**).
  - Both require an **external `10MΩ`** resistor between `XI` and `XO` (**SecA p.9**, **SecB p.7**); V3 says the `10MΩ` bias resistor is **integrated** and recommends **no external `10MΩ`** (**p.13**, **p.6**).
  - Maximum normal differential input amplitude is `800mVp` in SecA (**SecA pp.8–9**, table on **SecA p.76**) and in SecB `maximum input Vpp is 800mVpp in normal operation` in pin rows (**SecB pp.5–6**) plus electrical row `800` `mVp` with note `Peak-peak value` on **SecB p.89** (whose `CrossTalk` condition `UA=UB=UC=800mVp` continues the final `p` at the top of **SecB p.90**) vs `830mVp` peak in V3 (**pp.9–12**, table **p.31**). SecB also lists `4.096`–`11` MHz clock input range (**SecB p.90**) vs V3 typical-only `8.192` MHz (**p.31**).
  - SecA revision entry **`V3.0 修订说明`** on **SecA p.2** is a **manual revision label** (`在原RN8302 基础上升级为RN8302B`, `RN8302B 不支持二次侧CT 开短路功能`) — **not** chip silicon `V3版`.
- V3 PDF p.4 states detailed chip functions/operating methods must be read in `《锐能微三相计量芯片用户手册》` and V3-vs-other-version differences in `《锐能微三相计量芯片V3版简介》` (**p.4**). Neither attached manual is labeled as a V3-silicon edition on its cover (`SecA p.1`, `SecB p.1`) — see **O6**.

**Which V3 PDF variant the pin table below applies to:**

- Model **`RN8302B`** in chip **`V3版`** silicon: V3 `1 概述` explicitly includes `RN8302B\RN8302C\RN8306\RN7302\RN7306` and says `本手册适用于V3版本三相计量芯片` (**p.4**).
- Package **`LQFP44`** (`RN8302B` for `传统普通三相计量方案`, `封装为LQFP44` on **p.8**; `管脚数` `44` for `RN8302B` in Table 2-1 on **p.8**; `RN8302B、RN8302C和RN8306均为LQFP44绿色封装` on **p.9**). Pinout `图3-1 RN8302B V3 版管脚排列` on **p.15**.
- Physical top-mark identification of `V3版`: §7.1 `RN8302B 外观封装` on **p.37** — black dot = pin 1 (`1 脚标识`), `Renergy` mark, model `RN8302B`, lot string `LLLLLLLLLL` (`生产批次`), **7th character `C` = `V3 版`** (`第7 位为C 表示V3 版`).
- Package-feature boundary from Table 2-1 on **p.8** (`RN8302B` column; `×` = not present, `√` = present per footnote on p.8): `CF 数` `5`; `PM 脚` `√`; `EMM`/`NVM1`/`NVM2`/`SLEEP` `√`; `ADCIN 模式` `×` (p.8 text associates `ADCIN` with `RN8302C` using three external `RN8207D` ADCs — **p.8**); `HSCLK`/`HSDAO`/`HSCSN` (HSDC) `×`; `ADIN_MOD 脚`/`ADIN_CKO` `×`; `AIN1`/`AIN2` `×`; `INT2` `×` (`√` on RN8302C/RN8306). Dual SPI ports (`双路SPI 口`) on p.8 text are stated for `RN8306`/`RN7306`, not RN8302B (**p.8**).

---

## 2. RN8302B V3 44-pin table (from V3 PDF Table 3-1, cross-checked to pinout Fig 3-1)

All 44 rows come from the **`RN8302B` column** (column 1 of the five model pin-number columns) of Table 3-1 (**pp.9–14**, caption `表3-1 型号管脚比对表` at bottom of **p.14**) and were cross-checked pin-by-pin against **`图3-1 RN8302B V3 版管脚排列` on p.15** (pinout labels are embedded-image graphics not in the text layer; read visually from a 300-dpi page render; all 44 pin numbers and names match).

**Analog inputs stay `OPEN` (explicit rule):**

- The **14 analog sampling input pins** — **`IAP` (4), `IAN` (5), `IBP` (7), `IBN` (8), `ICP` (10), `ICN` (11), `VAP` (12), `VAN` (13), `VBP` (14), `VBN` (15), `VCP` (16), `VCN` (17), `INP` (18), `INN` (19)** (the 7 differential channels `IA`, `IB`, `IC`, `VA`, `VB`, `VC`, and neutral `IN` described on **pp.9–12**) all have **`Status` = `OPEN`** and **`Proposed net` = `Unassigned (TBD)`**.
- For those rows, **`Unassigned (TBD)` is NOT a `NC`/no-connect designation, NOT a "leave floating" instruction, and NOT a ground tie**. No sensing circuit is proposed or specified anywhere in this record: no CT/shunt burden resistors, voltage dividers, filter R/C values, buffers, protection networks, or external ADC circuits.
- `REFV` (pin 3) is reference-voltage I/O (`输入/输出`, internal reference output or external REF input, **p.9**), not one of the 14 analog sampling channel pins; its pin-level decoupling instruction from **p.9** is recorded as `SUPPORTED` while not proposing an external reference source.

| Pin | Name | Handling | Proposed net | Status | Page |
|---|---|---|---|---|---|
| 1 | `NC` | `NC` pin for `RN8302B`/`RN8302C` — leave floating (`悬空`). (`HSCSN` in this pin-1 group is for `RN8306`/`RN7306` only.) | Leave floating (no net) | `SUPPORTED` | 9 |
| 2 | `NC` | NC pin, leave floating (`NC 管脚，悬空`). | Leave floating (no net) | `SUPPORTED` | 9 |
| 3 | `REFV` | Reference voltage I/O (`输入/输出`): on-chip reference output or external REF input; decouple to analog ground with `1µF` ∥ `0.1µF` capacitor. | `REFV` (local reference decoupling node only) | `SUPPORTED` | 9 |
| 4 | `IAP` | Analog input (`输入`): positive analog input pin of current sampling channel A. | Unassigned (TBD) | `OPEN` | 9 |
| 5 | `IAN` | Analog input (`输入`): negative analog input pin of current sampling channel A. | Unassigned (TBD) | `OPEN` | 9 |
| 6 | `AGND` | Analog ground (`模拟地`). | `AGND` | `SUPPORTED` | 9 |
| 7 | `IBP` | Analog input (`输入`): positive analog input pin of current sampling channel B. | Unassigned (TBD) | `OPEN` | 9 |
| 8 | `IBN` | Analog input (`输入`): negative analog input pin of current sampling channel B. | Unassigned (TBD) | `OPEN` | 10 |
| 9 | `AVCC` | Analog power supply (`电源` / `模拟电源`): pin row prints `工作范围3.3V±10%、5V±10%` (5 V text conflicts with §5 supply table — see O1); decouple to analog ground with `4.7µF` ∥ `0.1µF`. | `AVCC` (propose 3.3 V nominal metering-domain analog rail; O1 open) | `PROPOSAL` | 10, 32 |
| 10 | `ICP` | Analog input (`输入`): positive analog input pin of current sampling channel C. | Unassigned (TBD) | `OPEN` | 10 |
| 11 | `ICN` | Analog input (`输入`): negative analog input pin of current sampling channel C. | Unassigned (TBD) | `OPEN` | 10 |
| 12 | `VAP` | Analog input (`输入`): positive analog input pin of voltage sampling channel A. | Unassigned (TBD) | `OPEN` | 10 |
| 13 | `VAN` | Analog input (`输入`): negative analog input pin of voltage sampling channel A (`VAN` row on p.11; number `13` in merged cell on p.10). | Unassigned (TBD) | `OPEN` | 10–11 |
| 14 | `VBP` | Analog input (`输入`), label `VBP`: row text describes voltage sampling channel B and prints `正、负模拟输入引脚` (`正、负` wording slip — see O8). | Unassigned (TBD) | `OPEN` | 11 |
| 15 | `VBN` | Analog input (`输入`): negative analog input pin of voltage sampling channel B. | Unassigned (TBD) | `OPEN` | 11 |
| 16 | `VCP` | Analog input (`输入`), label `VCP`: row text describes voltage sampling channel C and prints `正、负模拟输入引脚` (`正、负` wording slip — see O8). | Unassigned (TBD) | `OPEN` | 11 |
| 17 | `VCN` | Analog input (`输入`): negative analog input pin of voltage sampling channel C (`VCN` row starts on p.11; final `值830mVp。` on p.12). | Unassigned (TBD) | `OPEN` | 11–12 |
| 18 | `INP` | Analog input (`输入`): positive analog input pin of neutral-line current sampling channel (`零线电流采样通道`). | Unassigned (TBD) | `OPEN` | 12 |
| 19 | `INN` | Analog input (`输入`): negative analog input pin of neutral-line current sampling channel. | Unassigned (TBD) | `OPEN` | 12 |
| 20 | `RA` | Reserved pin (`保留管脚`): must connect to analog ground (`需接模拟地`). | `AGND` | `SUPPORTED` | 12 |
| 21 | `NC` | Label `NC`, but instruction is connect to analog ground (`NC 管脚，接模拟地`) — not leave-floating. | `AGND` | `SUPPORTED` | 12 |
| 22 | `CF5` | Calibration pulse output (`输出`, shared type cell for pins 22–26): configurable via `CFCFG` register as fundamental/full-wave (`基波/全波`), active/reactive/apparent (`有功/无功/视在`) combined-phase pulse or high-frequency combined-phase pulse. | `CF5` | `SUPPORTED` | 12 |
| 23 | `CF4` | Calibration pulse output (`输出`): shared description on p.12 (`CFCFG`-configurable `基波/全波`, `有功/无功/视在` combined-phase or high-frequency combined-phase pulse). | `CF4` | `SUPPORTED` | 12 |
| 24 | `CF3` | Calibration pulse output (`输出`): shared description on p.12 (`CFCFG`-configurable `基波/全波`, `有功/无功/视在` combined-phase or high-frequency combined-phase pulse). | `CF3` | `SUPPORTED` | 12 |
| 25 | `CF2` | Calibration pulse output (`输出`): shared description on p.12 (`CFCFG`-configurable `基波/全波`, `有功/无功/视在` combined-phase or high-frequency combined-phase pulse). | `CF2` | `SUPPORTED` | 12 |
| 26 | `CF1` | Calibration pulse output (`输出`): shared description on p.12 (`CFCFG`-configurable `基波/全波`, `有功/无功/视在` combined-phase or high-frequency combined-phase pulse). | `CF1` | `SUPPORTED` | 12 |
| 27 | `RSTN` | Reset input (`输入`), active low (`复位引脚，低电平有效`); internally floating (`内部悬空`), needs external power-supply connection or external `1KΩ` pull-up resistor. | `RSTN` (propose external `1KΩ` pull-up to `DVCC`) | `PROPOSAL` | 12 |
| 28 | `DVCC` | Digital power supply (`数字电源`): pin row prints `3.3V±10%、5V±10%` (5 V conflict — O1); decouple to digital ground with `4.7µF` ∥ `0.1µF`. | `DVCC` (propose 3.3 V nominal metering-domain digital rail; O1 open) | `PROPOSAL` | 12, 32 |
| 29 | `DGND` | Digital ground (`数字地`). | `DGND` | `SUPPORTED` | 12 |
| 30 | `NC` | Label `NC` for `RN8302B`: leave floating **or** connect to digital ground (`悬空或接数字地` — both allowed by text). | `DGND` (propose tying to digital ground) | `PROPOSAL` | 12 |
| 31 | `INTN1` | Interrupt output (`输出`), label `INTN1`: active low, default high; level toggles when an enabled interrupt event occurs; returns high when CPU clears corresponding flag via SPI. | `INTN1` | `SUPPORTED` | 13 |
| 32 | `SDO` | SPI serial data output (`输出`): chip sends data on `SCLK` rising edge; high-impedance output when `SCSN` is high. | `SDO` | `SUPPORTED` | 13 |
| 33 | `SCLK` | SPI serial clock input (`输入`): clock generated by MCU (`由MCU 产生`); master writes data at `SCLK` high level, chip takes data at `SCLK` falling edge. | `SCLK` | `SUPPORTED` | 13 |
| 34 | `SCSN` | SPI chip-select signal (`输入`), active low (`SPI 选择信号，低有效`). | `SCSN` | `SUPPORTED` | 13 |
| 35 | `SDI` | SPI serial data input (`输入`): serial data input to chip; data is valid on `SCLK` falling edge. | `SDI` | `SUPPORTED` | 13 |
| 36 | `XO` | Clock crystal output terminal (`时钟晶体的输出端`), type `输出`. | `XO` (propose crystal-mode node, crystal selected on `XI`/`XO`) | `PROPOSAL` | 13 |
| 37 | `XI` | Clock crystal input or external fed-in system clock input (`时钟晶体的输入端，或是外灌系统时钟输入`); crystal mode: typical `8.192MHz`, load capacitance typical `15pF`, ESR `<100` Ω (`小于100 欧姆`) recommended for >10× startup margin, integrated `10MΩ` bias resistor (external `10MΩ` recommended unnecessary). | `XI` (propose crystal-mode node on `XI`/`XO`; external clock option not selected) | `PROPOSAL` | 13 |
| 38 | `VO` | On-chip regulator module output (`内置稳压模块输出`); decouple to digital ground with `4.7µF` ∥ `0.1µF`; must not connect external load (`不可接外部负载`). | `VO` (local decoupling node only — no load fan-out) | `SUPPORTED` | 13 |
| 39 | `DGND` | Digital ground (`数字地`). | `DGND` | `SUPPORTED` | 13 |
| 40 | `DVCC` | Digital power supply (`数字电源`): pin row prints `3.3V±10%、5V±10%` (5 V conflict — O1); decouple to digital ground with `4.7µF` ∥ `0.1µF`. | `DVCC` (propose 3.3 V nominal metering-domain digital rail; O1 open) | `PROPOSAL` | 13, 32 |
| 41 | `RB` | Reserved pin (`保留管脚`): specific sub-row for `RN8302B`/`RN8302C` requires `DVCC` **or** digital ground (`需接DVCC 或数字地`). | `DGND` (propose tie to digital ground) | `PROPOSAL` | 13 |
| 42 | `PM` | Default operating-mode select input (`输入`): for `RN8302B`/`RN8302C` — `PM=1` default sleep mode `SLM`, `PM=0` default metering mode `EMM`; internally floating (`内部悬空`), needs external `1KΩ` pull-up resistor or ground (`电阻或接地` at top of p.14). | `PM` → `DGND` (propose `PM=0`, `EMM` default mode) | `PROPOSAL` | 13–14 |
| 43 | `RC` | Reserved pin (`保留管脚`), connect to digital ground (`接数字地`; printed model string in cell is `RN8302B/RN7306` — see O8). | `DGND` | `SUPPORTED` | 14 |
| 44 | `NC` | `NC` pin for `RN8302B` — leave floating (`RN8302B 为NC 管脚，悬空`). | Leave floating (no net) | `SUPPORTED` | 14 |

**Table notes and exact page backing for cross-page / shared items (all V3 PDF pages):**

1. **Pinout cross-check (`p.15`):** every `Pin`/`Name` pair above (`1 NC` … `44 NC`) matches `图3-1 RN8302B V3 版管脚排列` on **p.15** (pin-1 black dot at bottom-left, pins 1–11 along bottom, 12–22 right side bottom-to-top, 23–33 top right-to-left, 34–44 left side top-to-bottom on **p.15**).
2. **Why some `Page` cells span two pages:**
   - Pin 13 (`VAN`): merged pin-number cell `13` is on **p.10**; `VAN` label and RN8302B description row are at the top of **p.11**.
   - Pin 17 (`VCN`): number `17` and most of the `VCN` text are on **p.11**; the last fragment `值830mVp。` is at the top of **p.12**.
   - Pin 42 (`PM`): `PM` description starts on **p.13** and ends with `需外置上拉1KΩ` at the bottom of p.13; `电阻或接地。` is the continuation row at top of **p.14**.
   - Pins 9, 28, 40: decoupling and `3.3V±10%、5V±10%` text come from pin rows on **p.10** (`AVCC`), **p.12** (pin 28 `DVCC`), **p.13** (pin 40 `DVCC`); proposed 3.3 V nominal rail is proposed from the §5 `电源` table `3.0 / 3.3 / 3.6 V` on **p.32**.
3. **Analog-input chip pin limits (pin specs only — not a sensing circuit):** the seven differential channel pairs are described with fully differential input (`完全差分输入方式`) and maximum normal differential input amplitude **peak `830mVp`** (`正常工作最大差分输入幅值为峰值830mVp`), stated in specific sub-rows of Table 3-1 as follows (verified directly in the cell text on those pages): `IA` (`IAP` row on **p.9**, `IAN` row on **p.9** carrying `IAP、IAN...峰值830mVp`); `IB` (`IBP` row on **p.9**, `IBN` row on **p.10** carrying `IBP、IBN...峰值830mVp`, group on **pp.9–10**); `IC` (`ICP` and `ICN` rows on **p.10**, `ICP、ICN...峰值830mVp` in `ICN` row on **p.10**); `VA` (`VAP` row on **p.10**, `VAN` row on **p.11** carrying `VAP、VAN...峰值830mVp`, group on **pp.10–11**); `VB` (`VBP` row and `VBN` row on **p.11**, each printing `830mVp` on **p.11**); `VC` (`VCP` row on **p.11** printing `830mVp` and `VCN` row starting on **p.11** ending with `值830mVp。` on **p.12**); neutral current `IN` (`INP` row on **p.12** carrying `INP、INN...峰值830mVp` and `INN` row on **p.12**). Section `5 电气特性` `模拟输入` on **p.31** lists `最大差分输入信号电平` (`Vxpn`) max **`830` `mVp`** in the `最大` (Max) column (`x≈335–351` under `最大` `x≈333–354` on **p.31**) with note `峰值，PGA=1` (**p.31**). External sensing front-end design remains **`OPEN`** — no sensing circuit and no no-connect treatment for these 14 pins.
4. **`RB` pin 41 revision context (`p.2`):** `V1.2` revision item on **p.2** states `修订41 脚管脚说明，RN8302B/RN8302C 支持接地` (`2023-6-9`), consistent with pin 41 `RB` `需接DVCC 或数字地` on **p.13**. `V1.1` item 3 (`RN8306 的41 脚要求接地`) on **p.2** names `RN8306` only, not RN8302B (**p.2**).
5. **Interrupt naming (`p.8`, `p.13`, `p.32`):** pin 31 label is `INTN1` in Table 3-1 (**p.13**) and pinout (**p.15**), while `§5` electrical output rows on **p.32** label it `INTN` (`CF1-CF5、INTN逻辑输出高电平` `Voh` min `0.9Vcc` V at `Isource=4.5mA(3.3V)` and `逻辑输出低电平` `Vol` max `0.1Vcc` V at `Isink=7.4mA(3.3V)` — **p.32**). `INT2` resource is `×` for RN8302B in Table 2-1 (**p.8**) and `INTN2` row on **p.13** explicitly names only `RN8302C/RN8306/RN7306`.
6. **Shared-pin cells in Table 3-1 that are NOT for RN8302B:**
   - `AIN1` and `AIN2` on **p.12**: pin numbers (`21`, `22`) appear only in the `RN7306` column with RN8302B columns grey-shaded on **p.12**; `AIN1` and `AIN2` are `×` for `RN8302B` in Table 2-1 on **p.8**. The `V31 版本芯片` phrase inside those descriptions on **p.12** belongs to those RN7306-only rows — it is **not** an RN8302B variant name.
   - HSDC labels `HSCSN` (pin 1 group, for `RN8306/RN7306`, **p.9**), `HSCLK` (pin 42 group, for `RN8306/RN7306`, **p.13**), `HSDAO` (pin 44 group, for `RN8306/RN7306`, **p.14**): all `×` for `RN8302B` on **p.8**. Do not confuse substrings `SCLK`/`SCSN` inside `HSCLK`/`HSCSN` with SPI pins.
   - `ADIN_MOD` on pin 43 group (**p.14**) explicitly describes `RN8302C` (`ADIN_MOD 脚` = `×` for RN8302B on **p.8**); RN8302B pin 43 is `RC` (**p.14**, **p.15**). `ADIN_CKO` on pin 44 group (**p.14**) is for `RN8302C` (`×` on RN8302B per **p.8**); RN8302B pin 44 is `NC` (**p.14**, **p.15**).
7. **Simplified typical-application figures (`图4-1` on p.20, `图4-2` on p.21):** both are titled for `RN8302B/RN7302` jointly (**p.20** §4.1 three-phase four-wire, **p.21** §4.2 three-phase three-wire; TOC **p.3**) and **draw no pin numbers**. `PM`, `RA`, `RB`, `RC` and NC pins are not drawn in them (omitted from simplified drawings, not unreadable). `图4-1` (**p.20**) labels bottom terminals `AVCC`, `DVCC`, `RSTN`; `图4-2` (**p.21**) spells bottom digital supply label `VCC` inside the chip box and labels voltage inputs `UAP`, `UAN`, `UCP`, `UCN` (labels read visually from 600/800-dpi renders because they are image graphics). In these simplified figures the label vertical positions relative to pin circles are also uneven/staggered in places (visually seen on `pp.20–21`), so Table 3-1 (**pp.9–14**) and `图3-1` (**p.15**) alone govern pin mapping above.

---

## 3. Supply decoupling, crystal, and reset notes (V3 PDF)

All page numbers in §3.1–§3.3 below are **V3 PDF (`RN830x_RN730x-v3-datasheet.pdf`)** original PDF pages unless explicitly prefixed **`SecA`** or **`SecB`**. This is a written record of PDF statements, not a schematic or wiring drawing.

### 3.1 Supply decoupling, reference, and grounds

- **`AVCC` (pin 9):** analog supply (`模拟电源`). Pin row on **p.10** states `工作范围3.3V±10%、5V±10%` (both `3.3V±10%` and `5V±10%` printed) and requires decoupling to **analog ground** with **`4.7µF` capacitor parallel with `0.1µF` capacitor** (`4.7µF 电容并联0.1µF 电容到模拟地进行去耦`) — **p.10**.
- **`DVCC` (pins 28 and 40):** digital supply (`数字电源`). Pin rows state **`3.3V±10%、5V±10%`** and decoupling to **digital ground** with **`4.7µF` parallel `0.1µF`** (`到数字地`) — **p.12** (pin 28) and **p.13** (pin 40).
- **`§5` `电源` table (`5 电气特性`):** `模拟电源` symbol `AVCC` min **`3.0`**, typ **`3.3`**, max **`3.6`** V; `数字电源` symbol `DVCC` min **`3.0`**, typ **`3.3`**, max **`3.6`** V — all on **p.32** (column positions verified by text coordinates and rendered image). Family §1.1 feature bullet says `工作电压范围：3.3V±10%` (**p.6**). Accuracy and reference sections on **p.31** specify condition `DVCC=AVCC=3.3V±10%` (**p.31**); power/current section header on **p.32** specifies `DVCC=AVCC=3.3V±5％` (**p.32**). The **5 V conflict is O1** below — not resolved here.
- **`REFV` (pin 3):** on-chip reference voltage output **or** external REF input; decouple to **analog ground** with **`1µF` parallel `0.1µF`** capacitor (**p.9**). In `基准电压` table on **p.31** (condition `DVCC=AVCC=3.3V±10％`, `-40℃～+85℃` on **p.31**): output voltage `Vref` typical **`1.25` V** with note `1.25±1%` (**p.31**). Feature bullet on **p.6** also mentions built-in `1.25V` ADC reference (`内置1.25V ADC 基准电压...也可外接基准电压` — **p.6**). `REFV` pin input `极限参数` range is min **`-0.3`** to max **`AVCC +0.3` V** (**p.33**).
- **`VO` (pin 38):** on-chip regulator output (`内置稳压模块输出`), `输出` type. Decouple with **`4.7µF` parallel `0.1µF`** to **digital ground**; **must not connect external loads** (`注意，该引脚不可接外部负载`) — **p.13**. Absolute rating row `VO to DGND` min **`-0.3`**, max **`＋3` V** (top of **p.33**, continuing `极限参数` from **p.32**) — **p.33**.
- **`极限参数` supply-related limits:**
  - Bottom of **p.32** (`极限参数` header on **p.32**): `数字电源电压` `DVCC` min **`-0.3`**, max **`＋6` V**; `模拟电源电压` `AVCC` min **`-0.3`**, max **`＋6` V** (**p.32**).
  - Top of **p.33** (continuation rows of that same `极限参数` table; grey `极限参数` banner itself is on p.32): **`DVcc to DGND`** (printed `DVcc` with lowercase `cc`; symbol cell merged/blank on these rows) min **`-0.3`**, typ `--`, max **`＋3.7` V**; **`DVCC to AVCC`** min **`-0.3`**, max **`+0.3` V** (**p.33**).
  - `模拟差分输入` min `-2`, max `+2` V; digital input voltage relative to `GND` (`数字输入电压相对于GND`, symbol typeset `V` with subscript `IND` — text layer concatenates as `VIND`) min `-0.3`, typ `--`, max `DVCC` `+0.3` V (stacked two lines in Max cell); digital output voltage relative to `GND` (`数字输出电压相对于GND`, symbol typeset `V` with subscript `outD` — text layer `VoutD`) min `-0.3`, typ `--`, max `DVCC` `+0.3` V — all on **p.33** (feeds O1/O2).
- **Ground pins and tie-to-ground rules (V3 specifics differ from NC-grouping in SecA/SecB):**
  - `AGND` pin **6** = analog ground (`模拟地`, **p.9**); `DGND` pins **29** (**p.12**) and **39** (**p.13**) = digital ground (`数字地`).
  - `RA` pin **20**: reserved, **connect to analog ground** (`需接模拟地`, **p.12**). `NC` pin **21**: **connect to analog ground** (`NC 管脚，接模拟地`, **p.12**).
  - `RB` pin **41** (`RB`): reserved, connect to **`DVCC` or digital ground** for `RN8302B` (**p.13**). `RC` pin **43**: reserved, **connect to digital ground** (`接数字地`, **p.14**).
  - True floating `NC` pins for RN8302B are **pins 1 and 2** (`悬空`, **p.9**) and **pin 44** (`悬空`, **p.14**). Pin **30** `NC` is `悬空或接数字地` (floating **or** digital ground allowed, **p.12**) — proposed tie to `DGND` in §2 is a `PROPOSAL` choice.
  - Contrast with older manuals (do not copy): SecA groups `1, 2, 21, 30, 44` together as `不连接` on **SecA p.8** and SecB groups `1,2,21,30,44` as `Not connected` on **SecB p.5** — V3 Table 3-1 on **pp.12, 14** gives different handling for pins 21 and 30!
- **Drawn power/decoupling arrangement in `图4-1` (`p.20`) and `图4-2` (`p.21`)** (labels are embedded-image graphics, read visually at 600–800 dpi on **pp.20–21**; figures are shared `RN8302B/RN7302` schematics):
  - Top of chip (three pins drawn on the top border): labeled left-to-right `AGND`, `REFV`, `VO` in both figures (`VO` label text is printed slightly left of the third/rightmost pin circle, just after `REFV` — label placement is tight, so Table 3-1 and `图3-1` on **pp.9–15** govern pin positions). Drawn capacitor pairs (`pp.20, 21` — image labels read at 600–800 dpi): on the `REFV`/`AGND` side a pair labeled `1UF` (polarized symbol) and `0.1UF` going down to a `⏚` ground symbol, with `REFV` (middle circle) wire running to the opposite common node of that pair and the `AGND` pin wire drawn into that ground-side rail; and on the third-pin (`VO` side) a pair labeled `0.1UF` and `4.7UF` (polarized symbol) between the third top-pin wire and its `⏚` ground symbol. Those capacitance values match the Table 3-1 pin-row values `REFV` `1µF` ∥ `0.1µF` to `AGND` (**p.9**) and `VO` `4.7µF` ∥ `0.1µF` to `DGND` (**p.13**); for `AGND` vs `DGND` ground domains rely on Table 3-1 (**pp.9–13**), because the figures draw generic ground symbols `⏚` without printing `AGND`/`DGND` beside each symbol.
  - Bottom of chip: `AVCC` goes through a **`10 Ω`** resistor to the digital-supply node (`DVCC` label on **p.20**; `VCC` label inside box on **p.21**). On the `AVCC` side are `4.7UF` and `0.1UF` capacitors to ground; on the digital side are `0.1UF` and `4.7UF` capacitors to ground (**pp.20, 21**).
  - That digital-supply rail also feeds `RSTN` (see §3.3) and runs to block **`电池切换电路`** ("battery switching circuit"), which has input labels **`电网供电`** (grid supply) and **`电池供电`** (battery supply) (**pp.20, 21**). **No numeric voltage value (such as `3.3V` or `5V`) is printed on that supply rail in either figure** (**pp.20, 21**). Any metering-domain power source/rail architecture remains governed by `TP-D06` (`OPEN` in [decisions.md](decisions.md)).

### 3.2 Crystal / clock input

- **Pins on RN8302B:**
  - Pin **36** = `XO` (`输出`): clock crystal output terminal (`时钟晶体的输出端`) — **p.13** (pinout `36 XO` on **p.15**).
  - Pin **37** = `XI` (`输入`): clock crystal input terminal **or** external fed-in system clock input (`时钟晶体的输入端，或是外灌系统时钟输入`) — **p.13** (pinout `37 XI` on **p.15**). External-clock mode constraints are **OPEN** (`O7` below).
- **Frequency, load capacitance, ESR, and integrated bias resistor (V3 facts):**
  - Family feature bullet: `晶体8.192MHz，芯片集成10MΩ偏置电阻` ("Crystal 8.192 MHz, chip integrates 10 MΩ bias resistor") — **p.6**.
  - `XI` pin row on **p.13** (applies to RN8302B pin 37 per RN8302B column `37` on **p.13** and pinout **p.15**):
    - Clock crystal typical frequency **`8.192MHz`** (**p.13**).
    - Load capacitance typical **`15pF`** (`负载电容典型值15pF`) — **p.13** (relationship to drawn caps and `Cxi`/`Cxo` is **O9**).
    - Startup-margin ESR recommendation: `为保证10 倍以上的起振裕度，建议选择ESR 值小于100 欧姆的晶振` — choose ESR **less than `100` Ω** (`<100` Ω) for **>10×** startup oscillation margin (**p.13**).
    - Integrated bias resistor: `晶振10MΩ偏置电阻已集成，推荐外部无需跨接10MΩ电阻` — **`10MΩ` bias resistor already integrated**, recommend **no external `10MΩ` shunt resistor**; if an external `10MΩ` is bridged anyway, startup margin can still meet **greater than 5×** (`大于5倍`) applications (**p.13**, **p.6**).
  - **Electrical table `时钟输入` on `p.31`:**
    - `输入时钟频率范围` (label says "input clock frequency range"), symbol `fxi`: **`8.192` `MHz` in typical column only — min and max cells are blank** (**p.31**, verified by x-positions and rendered image).
    - `XI输入电容` symbol `Cxi`: typical **`15`**, unit printed **`pf`** (**p.31**).
    - `XO输入电容` symbol `Cxo`: typical **`15`**, unit printed **`pf`** — **label literally says `XO输入电容` ("XO input capacitance")** even though `XO` pin 36 is described as crystal output on **p.13** (**p.31** row label vs **p.13** pin function).
  - **Electrical `晶振ESR` row (top of `p.32`, continuing `时钟输入` from `p.31`):** symbol `ESR`, typical **`100`**, unit **`欧姆`** (Ω), note **`10倍起振裕度`** ("10× startup margin") — **p.32**. Note contrast: pin text on **p.13** recommends **`<100` Ω for `10倍以上` (`>10×`)** margin, while the electrical row lists **typ `100` Ω** with note `10倍起振裕度` — both reported verbatim here.
  - Operating-frequency test conditions `fosc=8.192MHz` also appear in bandwidth/phase rows on **p.31** and in EMM/ADCIN current rows on **p.32**, with `OSCI=8.192MHz` printed in NVM1 current row on **p.32** (**pp.31–32**).
- **Drawn crystal circuit (`p.20` `图4-1` and `p.21` `图4-2`; labels are image graphics read visually):**
  - Crystal symbol drawn between the `XI` line and `XO` line and labeled **`8.192MHz`** (visually typeset as `8.19` to the left of the crystal's lower vertical lead and `2` to its right, with `MHz` printed on the line below `8.19` — visually read on **p.20**, **p.21**).
  - **Two capacitors each labeled `15PF`**, one from the `XI` node and one from the `XO` node to a common ground symbol (`⏚`) — **p.20**, **p.21**.
  - **No external `10MΩ` resistor drawn** between `XI` and `XO` in either figure — consistent with integrated `10MΩ` on **p.13** (**pp.20, 21** visual check).
  - On `p.7` `图1-1 系统框图` block diagram: crystal symbol marked `8.192MHz` between `XI` and `XO` with two small capacitors drawn to ground, but **no capacitance values printed on those two capacitors** (**p.7**, read visually from 400-dpi render). `图1-1` on **p.7** is a family block diagram with signal names only and no pin numbers — not the RN8302B pinout.
- **Critical cross-document trap (do not apply SecA/SecB crystal bias to V3):** SecA (`RN8302B-datasheet.pdf` `版本4.0`) pin 37 `XI` row on **SecA p.9** explicitly says `该引脚和XO 引脚间需跨接10M 欧姆的电阻` (**external `10MΩ` must be bridged between `XI` and `XO`**), and `图1-3`/`图1-4` on **SecA p.10** draw a `10M` resistor across the `8.192 MHz` crystal. SecA also lists `fxi` typ `8.192` MHz, `Cxi`/`Cxo` `15` pf (`XO输入电容`), and `ESR` `100` Ω on **SecA p.76**, and its `V2.2` revision note on **SecA p.2** records adding the `<100` Ω ESR recommendation. SecB (`RN8302B-user-manual.pdf` `Rev.1.1`) also says external `10MΩ` is necessary on **SecB p.7** and gives `fxi` min `4.096` / typ `8.192` / max `11` MHz plus `XI Input Capacitance` `15` pf and `XO Output Capacitance` `Cxo` `15` pf on **SecB p.90** (note `Output` wording there vs `XO输入电容` on V3 p.31; SecB p.90 `Clock Input` table has no ESR row). Those belong to older silicon/manuals — V3 pin specs are on **pp.6, 13, 31–32** above.

### 3.3 Reset and power-monitoring thresholds

- **`RSTN` pin (pin 27):** `输入` type. Text on **p.12**: `复位引脚，低电平有效。内部悬空，需外接电源或外置1KΩ上拉电阻。` — reset pin, **active low**; **internally floating**; needs **external power-supply connection or external `1KΩ` pull-up resistor** (**p.12**). Pinout `27 RSTN` on **p.15**.
- **`RSTN` in typical-application figures (`p.20`, `p.21`; image labels read visually):** `RSTN` pin stub connects directly down to the same digital-supply rail node that follows the `10 Ω` resistor / digital decoupling caps and runs to `电池切换电路` (**p.20**, **p.21**). **No reset pushbutton, RC network, or separate pull-up resistor is drawn on `RSTN`** in these two figures (**pp.20, 21**) — it is tied straight to that supply rail in the drawings. Relationship between that tie and `需外接电源或外置1KΩ上拉电阻` choices is reflected in the proposed pull-up `PROPOSAL` in §2 and **O4** below.
- **`§5` `复位` electrical table — all rows on `p.32`** (grey section header row `复位` directly below `电源` on **p.32**; Min/Typ/Max positions verified by x-coordinates and rendered **p.32** image):

  | Printed group / row on p.32 | Symbol | Min (`最小`) | Typ (`典型`) | Max (`最大`) | Unit |
  |---|---|---|---|---|---|
  | `POR` — logic row `Vil` | `Vil` | — (blank) | — (blank) | **`2.45`** | `V` |
  | `POR` — logic row `Vih` | `Vih` | **`2.55`** | — (blank) | — (blank) | `V` |
  | `POR` — `复位时间` ("reset time") | (blank) | — (blank) | **`20`** | — (blank) | `ms` |
  | `BOR` — logic row `Vil` | `Vil` | — (blank) | — (blank) | **`2.7`** | `V` |
  | `BOR` — logic row `Vih` | `Vih` | **`2.8`** | — (blank) | — (blank) | `V` |
  | `BOR` — `复位时间` ("reset time") | (blank) | — (blank) | **`780`** | — (blank) | `μs` |
  | `VDET` — logic row `Vil` | `Vil` | — (blank) | — (blank) | **`1.25`** | `V` |
  | `VDET` — logic row `Vih` | `Vih` | **`1.35`** | — (blank) | — (blank) | `V` |
  | Leftmost col: `SLM→NVM1`, `SLM→EMM`, `NVM2→NVM1`, `NVM2→EMM`; adjacent label col: `唤醒复位` / `时间` (four rows sharing that label cell) | — (blank) | — (blank) | **`1.5`** in each of the four rows | — (blank) | `ms` |

  - **Page for every row in the mini-table above: `p.32`** (verified on rendered `p.32` and word coordinates).
  - **Acronyms only in V3 PDF:** V3 PDF prints only `POR`, `BOR`, `VDET` on **p.32** — it does **not** expand their names, state which rail each monitors, or state global-vs-local reset effects in the V3 text (`上电` has 0 occurrences in V3 text layer). What V3 provides on `POR`/`BOR`/`VDET` is strictly the table above on **p.32** (see **O3**).
  - **No `RSTN`-specific logic threshold or pulse width in `§5`:** the `数字接口` logic input rows on **p.32** explicitly name `SCLK、SCSN、SDI` (`Vil` max `0.3Vcc` V, `Vih` min `0.7Vcc` V — **p.32**), not `RSTN` (**O4**).
- **Related monitoring/mode items on other V3 pages (not reset tables):**
  - Family feature bullet `具有电源监控功能` ("has power-supply monitoring function") on **p.6** — **no numeric thresholds on p.6**.
  - `PM` pin **42** default operating mode selection (`PM=1` → `SLM`, `PM=0` → `EMM`, internal floating, external `1KΩ` pull-up or ground) on **pp.13–14** — that pin row does not contain the word `复位` on pp.13–14.
  - **No system-reset prose chapter in V3 PDF:** `目录` TOC on **p.3** lists sections `1 概述` (p.4), `2 型号资源比对` (p.8), `3 型号管脚比对` (p.9), `4 典型应用` (p.20), `5 电气特性` (p.31), `6 芯片封装` (p.34), `7 外观封装` (p.37), `8 包装信息` (p.40) — **no system-reset or SPI-protocol chapter** (`p.3`). Text word `复位` in V3 body occurs only on **p.12** and **p.32**. Page **p.4** explicitly defers detailed functions/operations to `《锐能微三相计量芯片用户手册》` (**p.4**).

---

## 4. Open items (O1–O8 from prior verified findings, plus O9)

Every item below is **`Status: OPEN`** for the V3 RN8302B core record. Bare page numbers are V3 PDF pages; secondary-manual pages are explicitly tagged `SecA` or `SecB`.

- **O1 — Supply voltage `5V±10%` vs `3.0–3.6 V` / `DVcc to DGND` `+3.7 V` conflict (`Status: OPEN`):**
  - `AVCC` pin 9 row (**p.10**) and `DVCC` pins 28, 40 rows (**pp.12, 13**) print `工作范围3.3V±10%、5V±10%` (5 V operation text), whereas family feature bullet (**p.6**) states only `工作电压范围：3.3V±10%`, the §5 `电源` table (**p.32**) lists `AVCC` and `DVCC` only as **min 3.0 / typ 3.3 / max 3.6 V**, and §5 test conditions on **p.31** and **p.32** use `3.3V±10%` / `3.3V±5%`.
  - Absolute limits disagree in presentation: bottom of **p.32** gives `DVCC` and `AVCC` supply absolute limits `-0.3` to `＋6` V, while **p.33** `极限参数` continuation gives `DVcc to DGND` max **`＋3.7` V** and `DVCC to AVCC` max `+0.3` V (`-0.3` to `+0.3` V). Applying `5V±10%` (`4.5`–`5.5` V, arithmetic from `5V±10%` string — range not printed as numbers) would exceed the 3.6 V supply-table max and the `+3.7` V `DVcc to DGND` row.
  - SecA (**SecA pp.7, 8, 9, 77**) and SecB (**SecB pp.4, 6, 90**) give only `3.0–3.6 V` operating range while also carrying `-0.3` to `+6` V and `-0.3` to `+3.7` V limit rows (**SecA p.77**, **SecB p.90**) — they do not resolve V3's text. §2 `AVCC`/`DVCC` proposed 3.3 V nominal rails are **`PROPOSAL`** entries until O1 is closed by authoritative manufacturer clarification.

- **O2 — Undefined `Vcc` in logic-level ratios and SPI I/O voltage tolerance (`Status: OPEN`):**
  - V3 `数字接口` table on **p.32** gives `SCLK、SCSN、SDI` `Vil` max **`0.3Vcc`** V and `Vih` min **`0.7Vcc`** V (and `CF1-CF5、INTN` `Voh` `0.9Vcc`/`Vol` `0.1Vcc` on **p.32**), but **`Vcc` is not defined** in V3 PDF (supply pin names are `AVCC` and `DVCC` on **pp.10, 12–13**).
  - Digital input/output absolute limits relative to `GND` on **p.33** are max `DVCC +0.3` V (**p.33**). Whether `SCLK`/`SCSN`/`SDI`/`SDO` tolerate 5 V logic inputs while `DVCC` runs at 3.3 V is **not stated** in V3 PDF.
  - Older manuals print fixed levels instead: `Vil` max `1.5` V, `Vih` min `2.2` V for `SCLK、SCSN、SDI` on **SecA p.76** and **SecB p.90** (`Voh`/`Vol` for `CF1-CF4` and `INTN` on SecA p.77 / SecB p.90 — values not applied here). Both older manuals also print `3.3V/5V兼容` / `3.3V/5V compatible` in their SPI chapter (**SecA p.72**, **SecB p.84**) — that phrase is **not in V3 PDF**. Applicability of 5 V IO compatibility to V3 `RN8302B` is unresolved.

- **O3 — Meaning of `POR`/`BOR`/`VDET` and reset-type behavior on V3 silicon (`Status: OPEN`):**
  - V3 PDF prints only acronyms `POR`, `BOR`, `VDET` and threshold/time numbers on **p.32** (§3.3 table above), without spelling out their functions or how they map to global/local resets.
  - Older manuals describe four reset types (power-up/power-down global; external pin, software, wake-up local) on **SecA pp.11–12** (§2.3 `系统复位`) and **SecB p.10** (§2.3 `System Reset`), and state **external pin reset and software reset are invalid in `SLM` sleep mode** (valid in `EMM`/`NVM1`/`NVM2`, current mode kept, partial register reset) on **SecA p.12** and **SecB p.10**. Detailed register-reset/mode-switching tables are in `§3.5` on **`SecA pp.62–64`** (`§3.5` heading, `3.5.1` and `3.5.2` on `SecA p.62`, `3.5.3` on `SecA pp.62–63`, `3.5.4` on `SecA pp.63–64`) and **`SecB pp.72–74`** (`§3.5` heading and `3.5.1` on `SecB p.72`, `3.5.2` on `SecB pp.72–73`, `3.5.3` on `SecB p.73`, `3.5.4` on `SecB pp.73–74`).
  - Power-monitor prose in older manuals says AVCC below `2.70V` causes global reset and above `2.82V` normal operation at room temperature (heading `2.1 电源监测` on **SecA p.12**, where `2.3 系统复位` heading appeared earlier on **SecA p.11** and continues onto **SecA p.12**; and **SecB §2.1 `Power Supply Monitoring` p.9** versus `2.3 System Reset` on **SecB p.10**), compared with V3 `BOR` `2.7`/`2.8` V rows on **p.32**.
  - Software reset command details in older manuals: `SOFTRST` command word **`0xFA`** written to software-reset register address **`82H`** (1 byte, default `0x00`, requires register write-enable) on **SecA §3.4.33 p.57** and **SecB §3.4.33 p.68**. None of this behavior/command/SLM rule is stated in V3 PDF — whether it applies unchanged to V3 `RN8302B` is **OPEN**.

- **O4 — `RSTN` pin logic thresholds, minimum pulse width, and tie vs pull-up (`Status: OPEN`):**
  - V3 gives only `低电平有效`, internal floating, and `需外接电源或外置1KΩ上拉电阻` on **p.12**; `§5` input `Vil`/`Vih` on **p.32** lists only `SCLK、SCSN、SDI` (**p.32**). No `RSTN`-specific Vih/Vil, minimum low pulse width, or RSTN pin capacitance is printed on **p.32** (or elsewhere in V3).
  - `图4-1` (**p.20**) and `图4-2` (**p.21**) draw `RSTN` tied directly to the digital-supply rail (no resistor on `RSTN` branch), consistent with the `外接电源` option in **p.12**, whereas the alternative `外置1KΩ上拉电阻` option leaves selection open for external supervisor/button interfaces — hardware interface choice and timing remain **OPEN**.

- **O5 — SPI protocol/timing/frame details, burst model, and `SCSN` pull-up on V3 (`Status: OPEN`):**
  - V3 pin facts on **p.13** (`SDO` 32, `SCLK` 33, `SCSN` 34, `SDI` 35, `INTN1` SPI mention on **p.13**) and speed/levels on **p.32** (`SPI接口速率` max `3.5M` `bps`; `SCLK/SCSN/SDI` `0.3Vcc`/`0.7Vcc`) are supported, **but V3 PDF has no SPI chapter** (TOC **p.3**): no SPI frame format, no `CMD`/`ADDR`/checksum byte definition, no setup/hold or SCLK high/low times, no SPI timing diagram, and no `SDO` Voh/Vol row (`Voh`/`Vol` on **p.32** name only `CF1-CF5、INTN`).
  - Burst descriptions in V3 are feature bullets: up to **64 consecutive address units × 3 bytes** for SPI burst waveform-cache read on **p.5** (`896` address units × 3 bytes cache buffer mentioned on **p.5**) and burst waveform-cache read plus **burst register read** up to `3.5Mbps` on **p.6**. These sit in family §1.1 bullets that also list HSDC and two interrupt pins on **p.6** — features that Table 2-1 (**p.8**) and pin table (**pp.9, 13, 14**) show are **not** all on RN8302B.
  - SPI slave-mode wording (`工作在从属方式` / `Operates in the slave mode`), `3.3V/5V` compatibility, checksum frame note, and `Burst 1/4/8/16` wording are in older manuals on **SecA p.72** and **SecB p.84** (write-protection feature bullet on **SecA p.7** and **SecB p.4**). Their `§5.3` frame sections (**SecA pp.72–74**, with `BL[1:0]` codes `00`/`01`/`10`/`11` = burst lengths 1/4/8/16 on **SecA p.73** and checksum `ADDR+CMD+DATA` single-byte sum inverted on **SecA p.74**; **SecB §5.3 pp.84–86**) use `1/4/8/16` burst-length encoding — how that relates to V3's "up to 64 address units" statement on **p.5** is not explained in V3. Timing sections in older manuals (**SecA `5.4`/`5.5` on SecA p.74, Fig 5-2 & `5.6` on SecA p.75; SecB `5.4`/`5.5` on SecB p.87, Fig 5-2 & `5.6` on SecB p.88**) are not V3-silicon verified (and **SecB p.87** contains conflicting rising/high-level vs falling-edge sentences inside §5.5 — a pre-erratum manual wording problem consistent with SecA's `V2.1` rising-edge fix note on **SecA p.2**). Note SPI mentions on V3 **pp.26–28** belong to `RN8302C` configuration instructions (`向RN8302C` on **pp.26, 28** and SPI read instruction on **p.27**) and V3 **p.30** belongs to `RN8306` (`向RN8306` on **p.30**) — not RN8302B.
  - `SCSN` pin row on V3 **p.13** says only `SPI 选择信号，低有效` (does not mention internal floating or external pull-up). SecA §5.2 on **SecA p.72** states `SCSN` is `内部悬空，建议外接上拉电阻` (internally floating, external pull-up recommended), and SecB §5.2 on **SecB p.84** recommends external pull-up resistors (`external pull-up resistors recommended`, without the "internally floating" phrase). Whether V3 `SCSN` floats internally is **OPEN**.
  - Also note SPI pins are on the metering side here: cross-barrier link selection between RN8302B and MCU (which signals cross barrier, isolator parts) is `TP-D05` (`OPEN` in [decisions.md](decisions.md)).

- **O6 — Which user-manual sections apply to V3 silicon (`Status: OPEN`):**
  - V3 PDF **p.4** explicitly says detailed chip functions and operating methods require `《锐能微三相计量芯片用户手册》` and differences between V3 and other chip versions are in `《锐能微三相计量芯片V3版简介》` (**p.4**).
  - Attached SecA is `版本：V4.0` (cover `SecA p.1`, latest revision date `2022-02-14` on `SecA p.4`) and attached SecB is `Version: 1.1` / `Rev.1.1` dated `2019-08-09` (`SecB p.1`), both predating V3 PDF's `V1.0` date `2023-4-24` (`p.2`), and both contain pre-V3 hardware details (pin 22 `CTT` and 4 CFs on `SecA p.9` / `SecB p.6` vs pin 22 `CF5` and 5 CFs on `p.8, p.12`; pin 3 `REFV` on `SecB p.5` cites `REFSEL (ADCCFG.14) = 0` and `10µF` with `0.1µF` to AGND whereas `REFV` decoupling is `1µF` with `0.1µF` to `AGND` on `SecA p.8` and V3 `p.9`; pin 38 `VO` decoupling is `1µF` with `0.1µF` on `SecA p.9` vs `10µF` with `0.1µF` on `SecB p.7` vs `4.7µF` with `0.1µF` on V3 `p.13` (SecA `p.4` `V4.0` note records `REFV,VO 管脚上推荐电容10uf 改成1uf` and `AVCC,DVCC 管脚上推荐电容10uf 改成4.7uf`); external `10MΩ` crystal bias on `SecA p.9`/`SecA p.10` (`图1-3`/`图1-4` `10M` labels) and `SecB p.7`). Which (if any) sections of those two attached manuals are valid for V3 `RN8302B` — beyond the V3 PDF's own pages — remains **OPEN** until the V3-specific user manual / V3 overview referenced on **p.4** is obtained and checked.

- **O7 — External clock feed into `XI` and `fxi` range (`Status: OPEN`):**
  - V3 `XI` pin 37 description permits `外灌系统时钟输入` (external fed-in system clock input) as an alternative to a clock crystal on `XI` (**p.13**), and `XO` pin 36 is described as crystal output (**p.13**).
  - V3 PDF does not state what to connect to or leave on `XO` pin 36 in external-clock mode, nor whether external clock amplitude/DC bias requirements differ from crystal mode — no such instructions appear on **p.13** or **p.31**.
  - Frequency range: `输入时钟频率范围` `fxi` on **p.31** has only typ **`8.192` MHz** with **min and max cells blank** (**p.31**). SecB's `4.096` min / `8.192` typ / `11` max MHz on **SecB p.90** (printed `4.09` over `6` in narrow cell on rendered p.90) is from the 2019 `Rev.1.1` manual and is **not** adopted for V3. Values remain **OPEN**.

- **O8 — Printed wording slips and naming inconsistencies inside V3 PDF (`Status: OPEN`):**
  - Pin numbers and RN8302B pin names themselves are supported by `图3-1` (**p.15**) and Table 3-1's `RN8302B` column (**pp.9–14**) — the 44 pins match 44/44. What remains `OPEN` below is why these printed wording/label slips occur and how the publisher intends them reconciled (or which string is canonical where two V3 strings differ), not the pin mapping used in §2.
  - `VBP` (pin 14) and `VCP` (pin 16) descriptions on **p.11** literally print `为电压采样通道B 的正、负模拟输入引脚` and `为电压采样通道C 的正、负模拟输入引脚` ("positive and negative analog input pins") even though separate pins `VBN` (15) and `VCN` (17) with negative-input text follow on the same page (**p.11**), and pinout on **p.15** shows `14 VBP`, `15 VBN`, `16 VCP`, `17 VCN`.
  - Pin 7 `IBP` row for `RN8302B` on **p.9** prints `为为IBP` (doubled `为` character, extracted as `为为IBP 管脚`) in `电流采样通道B 的正模拟输入引脚` (**p.9**).
  - Other-model sub-labels in the pin 15 and pin 17 groups print `/VAN` on **p.11**: pin 15 group lists `UB_DIN` (for `RN8302C`) and `UB_DIN /VAN` (for `RN8306`, text about B-channel external-ADC input and B-phase negative input), and pin 17 group lists `UC_DIN` and `UC_DIN /VAN` (for `RN8306`, C-channel text) — those labels belong to RN8302C/RN8306 columns, while RN8302B pin 15 is `VBN` and pin 17 is `VCN` on **p.11** and **p.15**.
  - Pin 43 `RC` description cell on **p.14** prints `RN8302B/RN7306 为保留管脚，接数字地。` (mentions `RN7306` alongside `RN8302B`), whereas other rows in the pin-43 group name `ADIN_MOD` for `RN8302C` and `ADIN_CKO` for `RN8306` on **p.14**. For RN8302B pin 43 = `RC` connect to digital ground is supported by **p.14** (RN8302B column `43` on **p.14**) and **p.15** and Table 2-1 (`ADIN_MOD 脚` `×` on **p.8**); author intent behind `RN7306` in that string is unexplained.
  - Pin 36 `XO` is type `输出` (`时钟晶体的输出端`) on **p.13** and in pinout `36 XO` on **p.15**, yet the electrical capacitance parameter `Cxo` on **p.31** carries the row label `XO输入电容` (`XO input capacitance`) — see **O9** on how `Cxo` relates to external capacitors.
  - `HSDC` is advertised in V3 §1.1 family bullets (`高速波形数据发送HSDC 接口，传输速率可达4.096Mbps` on **p.6**) and given an electrical row `HSDC接口速率` `4.096M` `bps` on **p.32** (read visually on rendered **p.32**), whereas HSDC pins `HSCSN`, `HSCLK`, `HSDAO` in Table 3-1 (**pp.9, 13, 14**) are explicitly described as `RN8306/RN7306` pins and RN8302B's pinout has `NC` pin 1 (**p.9**), `PM` pin 42 (**pp.13–14**) and `NC` pin 44 (**p.14**) in those positions — confirmed in `图3-1` on **p.15**.

- **O9 — Relationship between stated `15 pF` load capacitance, the two `15PF` capacitors drawn, and `Cxi`/`Cxo` (`Status: OPEN`):**
  - Three related but differently phrased sets of facts appear in V3 PDF:
    1. `XI` pin 37 description on **p.13** states `负载电容典型值15pF` — typical **load capacitance `15 pF`** (`p.13`). Feature bullet on **p.6** states crystal `8.192MHz` and integrated `10MΩ` bias resistor (no capacitor value on p.6).
    2. Typical-application schematics `图4-1` (**p.20**) and `图4-2` (**p.21**) draw **two external capacitors each labeled `15PF`** — one from `XI` node to ground symbol and one from `XO` node to ground symbol — with the `8.192 MHz` crystal between `XI` and `XO` (**pp.20, 21**, labels read visually from 600/800-dpi image renders; these figures are shared for `RN8302B/RN7302` per titles on **pp.20–21** and TOC **p.3**). (`图1-1` block diagram on **p.7** draws two capacitor symbols to ground under `XI`/`XO` crystal `8.192MHz` **without printed values** — **p.7**.)
    3. Electrical table `时钟输入` on **p.31** lists **`XI输入电容` symbol `Cxi` typical `15` (`pf`)** and **`XO输入电容` symbol `Cxo` typical `15` (`pf`)** on **p.31**.
  - What the V3 PDF **does not define** (hence OPEN):
    - It does not define whether `负载电容典型值15pF` on **p.13** is the crystal's specified effective load capacitance `C_L` that external components must together present, or a per-pin capacitor value to place externally — the word `负载电容` ("load capacitance") is not defined by formula in V3 PDF.
    - It does not state how the two `15PF` external capacitors drawn on **pp.20–21** combine with `Cxi` and `Cxo` listed as `15` `pf` each on **p.31**: `Cxi`/`Cxo` are tabulated under `时钟输入` and labeled `输入电容` (`Cxi` = "XI input capacitance", `Cxo` labeled literally `XO输入电容` on **p.31**, even though `XO` is `输出` on **p.13** — whereas older SecB p.90 calls it `XO Output Capacitance Cxo` typ `15` pf on **SecB p.90** and SecA p.76 uses `XO输入电容` on **SecA p.76**). That label wording difference reinforces the ambiguity between pin terminal capacitance and external shunt capacitance.
    - No formula, series/parallel combination rule, or PCB/trace stray-capacitance allowance is given in V3 PDF (**pp.13, 20, 21, 31** checked) to convert a crystal's `15 pF` load-capacitance rating into external capacitor values when `Cxi`/`Cxo` are `15 pf` (or vice versa).
  - Therefore this record **does not compute or prescribe external capacitor values** beyond reporting the exact printed/drawn `15` values above: §2 `XI`/`XO` handling quotes the p.13 `负载电容典型值15pF` text and cites **pp.20–21, 31** in §3.2 without selecting new capacitance values. The external capacitor selection for a chosen crystal must be confirmed against V3-specific application documentation or manufacturer guidance (**O6**, V3 p.4).

---

## 5. What is not recorded / explicit non-claims

- No `V3版` orderable order code is read from any PDF because none is printed (§1). `TP-D02` exact order code remains `OPEN` in [decisions.md](decisions.md).
- No SPI frame format, `SOFTRST` opcode for V3, `POR`/`BOR`/`VDET` full names, `Vcc` definition, or sensing front-end is asserted as V3-supported fact — these appear only as `OPEN` items (`O1`–`O8`, and `O9` for crystal capacitance relationships) or clearly labeled SecA/SecB background inside `OPEN` items.
- No PDF files, datasheet screenshots, or cropped datasheet images were copied into the repository; no `.kicad_sch`, `.kicad_pcb`, `.kicad_pro`, `.kicad_sym`, or `.kicad_mod` (or any KiCad) files were created or modified; only this Markdown file (`examples/three-phase-protection/rn8302b-afe-core.md`) is added.
