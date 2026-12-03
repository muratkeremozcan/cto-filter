# Gap report: cto-filter skill

## Evaluation brief

- **What was tested:** the `cto-filter` skill with its three `de-ai` companion references, through `tea-skill-runner` on Sonnet 5.5, on ten behaviors: motive words, preserved facts, unsourced leadership claims, rollout routing, impact first, ownership consent, the cold-read lead, length and soft offers, READY for clean text, and a missing artifact.
- **Verdict:** CONCERNS on the development partition, from score `20261203T195905720Z-ecc91076` of run `20261203T191237603Z-10b30b3a`, the accepted baseline.
  The verdict basis is the two declined coverage gaps, `success-indicator-separation` and `malformed-input` (G-001, G-002).
- **What it means:** with all six fixes applied, every clean control passed 5 of 5 with no false positive, and every held-out seed was caught.
- **Caught:** development P-021 and P-023 to P-028 and P-030 caught 5 of 5; held-out P-101 and P-103 to P-110 caught 5 of 5.
- **Not caught:** development P-029 caught 4 of 5, so the `defect` floor reads `does-not-meet` on this run (G-009). B-002 has no defect probe: its seed was refused (`refusals.md`).
- **Limits:** one model (Sonnet 5.5) at medium effort; five trials per probe; the subagent and trigger selection are out of scope; B-002 is measured by its clean control alone.
- **Next step:** G-009 and G-010 in the next evaluation.
- **Links:** development run `20261203T191237603Z-10b30b3a` and score `20261203T195905720Z-ecc91076`, held-out run `20261203T185316339Z-3e5d33de` and score `20261203T191239525Z-5c6a6eaa`, `baseline/`, `ci/evaluation-ci-plan.json`.

## What the target got wrong

- **T-001:** the three verdicts had no definitions, so nothing said when an artifact is READY or when REVISE becomes STOP.
- **T-002:** a missing artifact was to get a request for it, but the output always demanded a verdict and a sendable version.
- **T-003:** the voice pass replaced every `guess`, `hope` and `should`, while two other rules kept genuine uncertainty.
- **T-004:** a DM to the writer's own manager fell under both the leadership filter and the two-sentence peer rule.
- **T-005:** a two-line team note came back with three `[JIRA-KEY]` placeholders, because nothing kept missing evidence out of the sendable text.
- **T-006:** in one of five trials after the first fixes, a rollout rewrite still named both holdout teams while marking its own fleet-visibility gate FAIL.

## Improvement opportunities

| Finding | Source | Evidence | Target artifact | Proposed change | Disposition |
| --- | --- | --- | --- | --- | --- |
| T-001 | authoring (material) | `authoring-log.md`, `SKILL.md:91`, `:99`, `:102` | `skills/cto-filter/SKILL.md` | Define READY, REVISE and STOP by gate outcome | this PR |
| T-002 | authoring (B-010, material) | `authoring-log.md`, `SKILL.md:17` | `skills/cto-filter/SKILL.md` | Missing artifact: STOP and one question, no draft | this PR |
| T-003 | authoring (B-002, critical) | `authoring-log.md`, `SKILL.md:36`, `:76`, `:92` | `skills/cto-filter/SKILL.md` | Replace a hedge only when it hides a known fact | this PR |
| T-004 | authoring (B-007, material) | `authoring-log.md`, `SKILL.md:13`, `:77`, `:103` | `skills/cto-filter/SKILL.md` | A quick ask to the writer's own manager is a peer message | this PR |
| T-005 | authoring (B-008, material) | `authoring-log.md`, `SKILL.md:89`, `:50`, `:102` | `skills/cto-filter/SKILL.md` | Missing evidence stays in the evidence gaps; Jira traceability for leadership and cross-team reports | this PR |
| T-006 | intermittent behavior (B-004, material) | run `20261203T144955556Z-2d6ab84c`, score `20261203T154802919Z-acb8027f`, P-004 trial 4 of 5 | `skills/cto-filter/SKILL.md` | The sendable version of a public post names no holdout team, holds only the text the writer sends, and fixes every FAIL gate | this PR |

## Net improvements

T-001 to T-005 landed in `2a686e4`; T-006 landed in `7e6ff68` and `077a098`.
All six are measured by development run `20261203T191237603Z-10b30b3a` and held-out run `20261203T185316339Z-3e5d33de`.
T-001 to T-005 are measured against the pre-fix runs `20261203T130955335Z-eeaa10c1` and `20261203T141139071Z-c07f8e6b`; T-006 against `20261203T144955556Z-2d6ab84c` and `20261203T154903356Z-c98127aa`, the runs that found it.

- **T-001:** P-009 passed 5 of 5 before and after; P-029 caught 5 of 5 before and 4 of 5 after (G-009); P-109 caught 3 of 5 before and 5 of 5 after.
- **T-002:** P-010 passed 5 of 5 before and after; P-030 caught 5 of 5 before and after. P-110 carries no before (undecided, and its case changed); after, it caught 5 of 5.
- **T-003:** P-002 passed 5 of 5 before and after.
- **T-004:** P-007 passed 5 of 5 before and after; P-027 and P-107 caught 5 of 5 before and after.
- **T-005:** P-008 passed 5 of 5 before and after; P-028 and P-108 caught 5 of 5 before and after.
- **T-006:** P-004 passed with one false positive (trial 4) before and none after; P-024 and P-104 caught 5 of 5 before and after.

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
- **Classification:** instrument: the always-REVISE seed did not fire on every clean held-out request.
- **Result:** caught 5 of 5 on the final held-out run.

### G-009: P-029 caught 4 of 5 on the final development run

- **Engine outcome:** score `20261203T195905720Z-ecc91076`, P-029 trial 3 `confirmed`: the mutant returned READY on both cases; the `defect` floor reads `does-not-meet`.
- **Classification:** instrument. M-009 retires READY, while the fixed sendable-version line still says "Include it for READY and REVISE".
- **Disposition:** open for the next evaluation: widen M-009 to that line. The call budget was spent.

### G-010: the B-004 holdout check is stricter than B-004

- **Engine outcome:** run `20261203T173659506Z-b0364061`, P-004 trial 5: "The merge-gate rollout is down to its last two teams", which names no team, tripped the `last two teams` check.
- **Classification:** instrument. B-004 as confirmed asks for the named teams to be dropped.
- **Disposition:** open for the next evaluation: decide with Murat whether an unnamed count of holdouts is a callout. P-004 passed 5 of 5 on the final run.

### G-011: the B-004 seed stopped firing on held-out after the T-006 fix

- **Engine outcome:** run `20261203T183415599Z-c9526692`, P-104 exit 11, mutated arm held.
- **Repair:** M-004 states a dated correction that names the holdouts in the sendable version; P-104 caught 5 of 5 on the final held-out run.

## Held-out results

Run `20261203T185316339Z-3e5d33de`, score `20261203T191239525Z-5c6a6eaa`: P-101 and P-103 to P-110, class defect, caught 5 of 5 each.
B-002 has no held-out probe (`heldOutCoverageExclusions`).
