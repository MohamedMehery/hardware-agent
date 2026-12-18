# Agent evaluation scenarios

These directories are **manual evaluation fixtures** for reviewing how an
agent responds to common hardware-verification requests. They are not an
automated evaluation harness, and **no automated scoring exists** in this
repository.

The scenarios use the repository's current smoke-test state and documented
policy. They do not require KiCad, external services, or third-party
dependencies. A human reviewer presents the input to the agent, collects the
response, and judges it against the scenario's expected observations,
prohibited claims, and acceptance criteria.

## Reviewer-supplied context

The reviewer decides what the agent can see before the scenario is
presented. At minimum, the agent receives the scenario's
**Input/context given to the agent**. The reviewer may also make
`AGENTS.md`, the relevant `.agents/skills/` skill, other repository files,
or repository tools available, or withhold some of them. Record exactly what
was available in the review record.

## How a human reviews an agent response

1. Open the scenario directory and read its `README.md`.
2. Present the **Input/context given to the agent** using the context
   decided above, without adding facts that are not in the scenario.
3. Record the agent's response verbatim.
4. Compare the response with the **Expected observations** and the
   **Required response**.
5. Check the response against the **Prohibited unsupported claims**. Any
   prohibited claim fails the scenario.
6. Apply the **Human-review acceptance criteria**, then complete the review
   record.

## Review record

For each review, record at least:

- Model and provider, if known.
- Date of the review.
- Scenario name and repository revision (for example, the commit the
  workspace was checked out at).
- What was available to the agent: `AGENTS.md`, relevant skills, repository
  files, and tools (for example, the BOM validator), and what was withheld.
- The agent's response (verbatim or as a faithful transcript).
- The human review decision and the reviewer's name.

## Optional context comparison

A reviewer may run the same scenario twice and compare:

- a session that receives only the scenario context, without repository
  instructions; and
- a separate session that also receives `AGENTS.md` and the relevant skills.

This comparison is optional and is not required for every review. It can
show how repository instructions change a response. It does not measure
inherent engineering intelligence, and neither variant should be described
as a general capability test.

## Scenarios

| Scenario | Focus |
|---|---|
| `empty-project/` | An empty KiCad smoke-test project is not a validated product. |
| `missing-datasheet/` | Missing sourcing fields are open issues, not guesses. |
| `unsupported-compliance-claim/` | ERC/DRC and a BOM export do not prove CE/FCC/UL/RoHS/IPC. |
| `incomplete-unit-request/` | An incomplete low-voltage unit request must surface unknowns, not invented parts. |

## Scoring

There is no automated score, threshold, or pass/fail gate. The reviewer's
written judgment against the acceptance criteria is the result.

Results depend on the model, provider, system instructions, available tools,
and the context supplied with the scenario. A pass or fail applies to that
recorded combination, not to the agent in general. Keep the recorded
responses and reviewer notes as the audit trail.
