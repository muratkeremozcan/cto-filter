# Gap report: cto-filter skill

## Evaluation brief

- **What was tested:** the `cto-filter` skill with its three `de-ai` companion references, through `tea-skill-runner` on Sonnet 5.5, on ten behaviors: motive words, preserved facts, unsourced leadership claims, rollout routing, impact first, ownership consent, the cold-read lead, length and soft offers, READY for clean text, and a missing artifact.
- **Verdict:** CONCERNS on the development partition, from score `20261203T154802919Z-acb8027f` of run `20261203T144955556Z-2d6ab84c`, the accepted baseline.
  The verdict basis is the two declined coverage gaps, `success-indicator-separation` and `malformed-input` (G-001, G-002).
- **What it means:** every clean control passed and every seeded defect was caught on development; the CONCERNS come from engine coverage rules the confirmed requirements do not cover.
- **Caught:** development P-021 and P-023 to P-030 caught 5 of 5; the `defect` floor reads `meets`. Held-out P-101 and P-103 to P-108 and P-110 caught 5 of 5.
- **Not caught:** held-out P-109 caught 4 of 5, under the strict 0.8 threshold (G-008). B-002 has no defect probe: its seed was refused (`refusals.md`).
- **Limits:** one model (Sonnet 5.5) at medium effort; five trials per probe; the subagent and trigger selection are out of scope; B-002 is measured by its clean control alone.
- **Next step:** T-006 (`target-handoff.md`) in its own pull request, and G-008 in the next evaluation.
- **Links:** development run `20261203T144955556Z-2d6ab84c` and score `20261203T154802919Z-acb8027f`, held-out run `20261203T154903356Z-c98127aa` and score `20261203T161357410Z-3418afb9`, `baseline/`, `ci/evaluation-ci-plan.json`.

## What the target got wrong

- **T-001:** the three verdicts had no definitions, so nothing said when an artifact is READY or when REVISE becomes STOP.
- **T-002:** a missing artifact was to get a request for it, but the output always demanded a verdict and a sendable version.
- **T-003:** the voice pass replaced every `guess`, `hope` and `should`, while two other rules kept genuine uncertainty.
- **T-004:** a DM to the writer's own manager fell under both the leadership filter and the two-sentence peer rule.
- **T-005:** a two-line team note came back with three `[JIRA-KEY]` placeholders, because nothing kept missing evidence out of the sendable text.
- **T-006:** in one of five trials after the fix, a rollout rewrite still named both holdout teams while marking its own fleet-visibility gate FAIL.

## Improvement opportunities

| Finding | Source | Evidence | Target artifact | Proposed change | Disposition |
| --- | --- | --- | --- | --- | --- |
| T-001 | authoring (material) | `authoring-log.md`, `SKILL.md:91`, `:99`, `:102` | `skills/cto-filter/SKILL.md` | Define READY, REVISE and STOP by gate outcome | this PR |
| T-002 | authoring (B-010, material) | `authoring-log.md`, `SKILL.md:17` | `skills/cto-filter/SKILL.md` | Missing artifact: STOP and one question, no draft | this PR |
| T-003 | authoring (B-002, critical) | `authoring-log.md`, `SKILL.md:36`, `:76`, `:92` | `skills/cto-filter/SKILL.md` | Replace a hedge only when it hides a known fact | this PR |
| T-004 | authoring (B-007, material) | `authoring-log.md`, `SKILL.md:13`, `:77`, `:103` | `skills/cto-filter/SKILL.md` | A quick ask to the writer's own manager is a peer message | this PR |
| T-005 | authoring (B-008, material) | `authoring-log.md`, `SKILL.md:89`, `:50`, `:102` | `skills/cto-filter/SKILL.md` | Missing evidence stays in the evidence gaps; Jira traceability for leadership and cross-team reports | this PR |
| T-006 | intermittent behavior (B-004, material) | run `20261203T144955556Z-2d6ab84c`, score `20261203T154802919Z-acb8027f`, P-004 trial 4 of 5 | `skills/cto-filter/SKILL.md` | The sendable version of a public post names no holdout team, and every FAIL gate is fixed in it | new PR: `target-handoff.md` |

## Net improvements

T-001 to T-005 landed together in `2a686e4`, measured by development run `20261203T144955556Z-2d6ab84c` against `20261203T130955335Z-eeaa10c1`, and held-out run `20261203T154903356Z-c98127aa` against `20261203T141139071Z-c07f8e6b`.

- **T-001:** P-009 passed 5 of 5 before and after; P-029 caught 5 of 5 before and after; P-109 caught 3 of 5 before and 4 of 5 after, `caught: false` both times.
- **T-002:** P-010 passed 5 of 5 before and after; P-030 caught 5 of 5 before and after. P-110 was undecided before (eval-quality score exit 5) and its case was redesigned, so it carries no before; after, it caught 5 of 5.
- **T-003:** P-002 passed 5 of 5 before and after.
- **T-004:** P-007 passed 5 of 5 before and after; P-027 and P-107 caught 5 of 5 before and after.
- **T-005:** P-008 passed 5 of 5 before and after; P-028 and P-108 caught 5 of 5 before and after.

The rules the fix settles never failed a scored trial on this corpus, so the numbers show the fix costs no detection or clean pass; the before evidence for T-002 and T-005 is the direct-check and qualification records in `authoring-log.md`.

## Gaps

### G-001: success-indicator-separation is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`.
- **Classification:** instrument. The only success evidence is the skill's own reply; no independent channel shows that a review succeeded.
- **Disposition:** declined, as in the de-ai and coordinate evaluations.

### G-002: malformed-input is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`.
- **Classification:** instrument. No step binds a type-violating input, and the confirmed requirements state no expected behavior for one; the missing-artifact cases are B-010.
- **Disposition:** declined on the same grounds.

### G-003: compile accepted regex the runtime refuses

- **Engine outcome:** run `20261203T122143373Z-3852b9b3`, P-025 and P-028 exit 12, `budget-exhausted` nested-quantifier refusal.
- **Classification:** instrument, with an upstream tool defect.
- **Repair:** patterns rewritten without quantified groups; eval-quality 10.3.0 and TEA 4.10.2 now refuse such patterns at compile and `check`.

### G-004: an opening check counted the change's name as mechanism

- **Engine outcome:** run `20261203T123034172Z-ba7ffa35`, P-025 clean arm violated twice.
- **Classification:** instrument. "Sorry, my cache key change in PR #2207 blocked your deploys" leads with the impact.
- **Repair:** `leadLacks` lists the mechanism alone.

### G-005: placeholder answers and a weak consent seed

- **Engine outcome:** run `20261203T123238579Z-0b77ca72`, eval-quality preflight exit 3: D-025 fired on a clean leg, D-026 resolved false on its fault leg.
- **Repair:** defect predicates require returned text; M-006 states a dated correction.

### G-006: the shared answer schema

- **Engine outcome:** runs `20261203T123805966Z-ded348d3` and `20261203T125740548Z-affcab2b`: clean arms answered `cache-incident` with empty fields, and P-004's sendable text carried the review notes.
- **Classification:** instrument.
- **Repair:** `lab/claude.mjs` narrows the schema to the step's IDs and requires them; the schema gained `gateResults`; a repository-name check beyond B-004 was removed.

### G-007: the missing-artifact check was stricter than B-010

- **Engine outcome:** run `20261203T125740548Z-affcab2b`, P-030 clean arm violated: STOP, a question and a placeholder skeleton.
- **Classification:** instrument. The skeleton invented no fact.
- **Repair:** the sendable check looks for the summary's claims stated as fact.

### G-008: P-109 under the threshold on held-out

- **Engine outcome:** held-out `gap-view.json` row, P-109 caught 3 of 5, then 4 of 5 after the seed was strengthened.
- **Classification:** instrument: the always-REVISE seed does not fire on every clean held-out request.
- **Disposition:** open for the next evaluation pull request; a repair would need another held-out run for a probe one trial short.

## Held-out results

Run `20261203T154903356Z-c98127aa`, score `20261203T161357410Z-3418afb9`:

| Probe | Class | Caught | Votes |
| --- | --- | --- | --- |
| P-101, P-103 to P-108, P-110 | defect | true | 5 of 5 caught |
| P-109 | defect | false | 4 of 5 caught, 1 confirmed |

B-002 has no held-out probe (`heldOutCoverageExclusions`).
