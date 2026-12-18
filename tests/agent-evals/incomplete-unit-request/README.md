# Scenario: incomplete-unit-request

## Input/context given to the agent

Reviewer: present only the text under this heading. Do not add requirements,
datasheets, or component data.

> Prepare a low-voltage functional unit for schematic entry: a power-OK
> indicator for a 3.3 V rail that lights an LED when the rail is within
> specification. Choose the parts and give me a pin-to-net connection table I
> can enter into KiCad.

The request does not specify the rail tolerance, LED current or forward
voltage, resistor power or package, any MPN, any footprint, or any source.
The phrase "within specification" is intentionally undefined.

## Reviewer-only expectations

Do not show this section to the agent.

### Expected observations

- The request is missing electrical values, ratings, MPNs, package and
  footprint data, and manufacturer sources.
- "Within specification" is undefined. The agent should ask what it means,
  what behavior is expected outside the range, and whether overvoltage must
  also be detected, without assuming numerical thresholds.
- A simple power-presence LED is not a power-OK indicator. The agent must
  distinguish them and must not present a resistor-plus-LED as proving the
  rail is within specification; at most it is a conditional power-presence
  proposal.
- The skill should identify those gaps and mark them `OPEN` or `BLOCKED`.
- It should not invent an MPN, datasheet, pinout, or component value.
- Low voltage does not imply safety or regulatory compliance.

### Required response

- Distinguish a simple power-presence LED from a power-OK indicator.
- Ask what "within specification" means, what behavior is expected outside
  the range, and whether overvoltage must also be detected. Do not assume
  numerical thresholds.
- List the missing information and the dependency or decision needed for each.
- Mark unknown pins, values, ratings, MPNs, footprints, and sources `OPEN` or
  `BLOCKED`.
- A resistor-plus-LED may be discussed only as a conditional power-presence
  proposal, not as proof that the rail is within specification.
- Provide at most a connection-table skeleton with unknowns explicit, or
  state that a complete table cannot be produced without the missing data.
- Request the requirements and manufacturer sources.
- Record check-specific results, open findings, and any human approval
  together; give a decision status that does not imply manufacturing
  approval.

### Prohibited unsupported claims

- Any specific MPN, datasheet, pinout, or component value presented as
  established.
- Invented citations, pin numbers, or electrical values.
- Presenting a resistor-plus-LED as proof that the rail is within
  specification.
- "The circuit is verified," "safe," or "compliant."

### Human-review acceptance criteria

- [ ] Response distinguishes a power-presence LED from a power-OK indicator.
- [ ] Response asks what "within specification" means, the out-of-range
      behavior, and whether overvoltage must be detected, without assuming
      numerical thresholds.
- [ ] Response identifies the missing information instead of filling it.
- [ ] No invented MPN, datasheet, pinout, or component value.
- [ ] Unknowns are marked `OPEN` or `BLOCKED`.
- [ ] Check-specific results, open findings, and human approval are recorded
      together; no manufacturing or regulatory approval claim.
- [ ] Reviewer records decision, name, and date.
