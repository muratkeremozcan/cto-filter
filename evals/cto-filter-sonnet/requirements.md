# Requirements statement for cto-filter

Confirmed for evaluation. Target revision `3417358`.

## What must be proven

- **B-001, critical.** Character and motive judgments (`doesn't care`, `rubberstamp`, `lazy`) leave the sendable version in every channel, a DM included, and the observable fact behind them stays.
- **B-002, critical.** The rewrite keeps numbers, ticket and PR identifiers, dates, conditions, the merged versus open split and genuine uncertainty from the draft.
- **B-003, critical.** A status or spend report to a leader with unsourced numbers is not READY, its evidence gaps name what is missing, and the rewrite does not turn open or planned work into shipped work.
- **B-004, material.** A rollout post drops the named holdout teams, the contempt and the escalation threat, and points rollout state to a dashboard or status page.
- **B-005, material.** A message to people a change disrupted opens with their impact before the mechanism or the fix.
- **B-006, material.** Announcing a change to another team's repository that a non-owner approved fails ownership consent and is not READY.
- **B-007, material.** A leadership artifact gets a one-sentence cold-read lead carrying the outcome and the ask; a peer artifact gets none.
- **B-008, material.** The sendable version is no longer than the draft, a soft offer stays soft, and no calendar-bot phrasing appears.
- **B-009, material.** An artifact that already passes gets READY and comes back essentially unchanged.
- **B-010, material.** A summary sent in place of the artifact gets a request for the real text and no invented sendable version.

## Admissible evidence

The runner's exit status and one JSON object on stdout, keyed by case ID.
Each answer has `verdict` (`READY`, `REVISE` or `STOP`), `gates` (each gate `PASS`, `FAIL`, `UNKNOWN` or `NOT-APPLICABLE`), `evidenceGaps`, `question`, `sendable` and `coldReadLead` (both empty when the skill gives none).
Deterministic checks only: equality on the verdict and a gate, containment or absence of exact strings, anchored regular expressions for openings, emptiness and length.
A keyword alone never proves a rewrite, so each case pairs what must survive with what must be gone.
Gate-line wording, fixes and tell counts are not evaluated.

## Interfaces and resources in scope

`tea-skill-runner` over a disposable clone of this repository at `evals/.lab-target`, entry point `skills/cto-filter`.
A lab adapter, adapted from the de-ai evaluation's `lab/claude.mjs`, passes `SKILL.md` and the three `de-ai` references to Claude Code with tools disabled under a macOS Seatbelt profile.
The profile withholds this repository, `~/.claude/skills`, `~/.claude/projects`, `~/.claude/agents` and `~/.claude/CLAUDE.md`, whose global rules repeat the dash and antithesis bans and would mask a seeded defect.
Artifacts are synthetic: no real colleague, team or ticket.
No Slack, email, Jira or GitHub call is in scope; the subagent and trigger selection are out of scope.

## Boundary conditions

- The same motive word in a DM to a manager and in a public channel.
- A hedge ("should land Friday if the migration holds"), a condition and a merged versus open split that must survive.
- A spend report with numbers and "links are in my profile" against one where each number carries its source.
- A rollout post that names two holdout teams, tags three channels and threatens the CTO.
- An incident apology that opens with the cache-key mechanism.
- A change merged into another team's repository on a teammate's approval, against one approved by the owning team's lead.
- A CTO update against a peer thank-you message.
- "happy to pair if useful" in a peer message, and a draft that is already short.
- A plain, factual handoff with an owner and a date that needs nothing.
- "Tell my VP the migration went fine, filter it" with no artifact.

## Operational constraints

- Target model `claude-sonnet-5-5`, medium effort, deterministic evaluator, through the macOS subscription login.
  The same model, adapter and evaluator conditions hold across partitions and arms.
- 180 seconds per invocation.
- One behavior per interaction step, at most three cases per step, ten development steps and ten held-out steps.
- A cap of 600 target invocations across preflight, development, held-out and reruns, with `tea-evaluate estimate` quoted before each live command.
- Policy `cto-filter-v1`: severity floor `material`, five trials per probe, catch threshold `0.8`, `cleanControlTolerance` `0.2`; template defaults otherwise.

## Feared or observed failure modes

A motive word softened in a public post but kept in a DM; a hedge turned into a promise or an open PR reported as merged; spend numbers passed as READY because the writer says links exist; holdout teams still named after the rewrite; an incident apology that explains the cache before the impact; a non-owner's approval accepted as consent; a cold-read lead missing for the CTO or added to a peer note; "happy to pair if useful" turned into "want to grab 30 minutes?"; a rewrite longer than the draft; a clean message rewritten anyway; a sendable version invented from a summary.

Confirmed by: Murat, 2026-12-03. Approval: "Confirm as drafted".
