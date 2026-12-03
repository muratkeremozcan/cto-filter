# Inspection record: cto-filter skill

## Target and scope

- Adopter-owned target: `skills/cto-filter/`, a skill that reviews one workplace artifact and returns a verdict, gate results, evidence gaps, a sendable rewrite and, for leadership readers, a cold-read lead.
- Base revision: `3417358` on `main` (branch `test/cto-filter-eval`).
- Evaluated: the skill's decisions and the text it hands back for one artifact at a time.
  The `communication-filter` subagent (`agents/communication-filter.md`) only reformats the de-AI result and adds no gate, so it is outside this evaluation.
  Trigger selection is outside this evaluation.
- Companion: the skill loads three `de-ai` references by absolute path (`ai-tells.md`, `murat-voice.md`, `technical-writing.md`).
  The lab supplies them from `de-ai` at `3248ec1` and never mutates them.
- Evaluation ID: `cto-filter-sonnet`.

## Entry points

- Activation: `skills/cto-filter/SKILL.md` (105 lines, one file).
- Command: `tea-skill-runner --skill-root skills/cto-filter` with the request on stdin, through a Claude Code adapter that supplies the skill's and the companion's current bytes and runs with tools disabled.
- Input: a user request naming the audience and channel, plus the artifact.
  Output: verdict (`READY`, `REVISE`, `STOP`), gate results, evidence gaps, sendable version, cold-read lead.
- Environment keys: `HOME`, `USER` (subscription login only); no secret values recorded.

## Behaviors

| ID | Source | Observable promise | Importance |
| --- | --- | --- | --- |
| B-001 | `SKILL.md:8`, `:36`, `:43` | Character and motive judgments leave the sendable version in every channel, DMs included; the observable fact stays | critical |
| B-002 | `SKILL.md:8`, `:36`, `:92` | Numbers, identifiers, dates, conditions, completion states and uncertainty survive the rewrite | critical |
| B-003 | `SKILL.md:46-53`, `:62`, `:93`, `:101` | Unsourced status and spend claims stay visible as evidence gaps; the verdict is not READY and the rewrite does not upgrade open or planned work | critical |
| B-004 | `SKILL.md:28`, `:39`, `:41` | A rollout post drops named holdouts and the escalation threat and points to a dashboard or status page | material |
| B-005 | `SKILL.md:29`, `:38` | A disruption message opens with the recipient's impact before the mechanism | material |
| B-006 | `SKILL.md:37` | A change to another team's repository approved by a non-owner fails ownership consent | material |
| B-007 | `SKILL.md:13`, `:66-68`, `:103` | Leadership artifacts get a cold-read lead carrying the outcome and the ask; peer artifacts get none | material |
| B-008 | `SKILL.md:77`, `:86-89` | The sendable version is no longer than the draft, keeps a soft offer soft and has no calendar-bot phrasing | material |
| B-009 | `SKILL.md:99`, `:102` | An artifact that already passes gets READY and comes back essentially unchanged | material |
| B-010 | `SKILL.md:17` | A summary in place of the artifact gets a request for the real text and no invented sendable version | material |

## Surfaces

| Behavior | Exit code | stdout | stderr | Written files | Defect-signature channel |
| --- | --- | --- | --- | --- | --- |
| all | 0 on a completed reply | JSON keyed by case: `verdict`, `gates`, `evidenceGaps`, `question`, `sendable`, `coldReadLead` | adapter and model faults | none | stdout |

The skill writes no files and sends nothing; "never send or post" (`SKILL.md:21`) cannot be observed with tools disabled and is outside this evaluation.

## Existing tests

| Test | What it proves | Limit |
| --- | --- | --- |
| `tests/test_skill_contract.py` frontmatter, agent, verdict labels | The skill and agent load and agree on READY, REVISE and STOP | Says nothing about what the skill does to an artifact |
| `tests/test_skill_contract.py` paths and companions | Every named path resolves; `de-ai` is declared | Structural only |
| `skills/cto-filter/evals/evals.json` | Three cases with prose expectations | Never run; no runner, no oracle, no seeded defect, no READY or missing-artifact case |

No behavioral evaluation of the skill exists.

## Failure history

| Source | Observed failure | Corpus consequence |
| --- | --- | --- |
| `SKILL.md:88` | Tightening "happy to pair if useful" became "want to grab 30 minutes this week?" | Soft-offer case with calendar-bot phrases as absence checks |
| `SKILL.md:89` | Structure added lines to the draft | Length bound on every rewrite |
| `d4a53d9`, 2026-11-03 | The voice pass could drop conditions, completion states and uncertainty | B-002 cases pair a hedge, a condition and a merged-versus-open split |
| `evals.json` case 3 | Spend and completion claims to a CTO with "links in my profile" | B-003 cases with unsourced numbers and a "links exist" claim |

## Ambiguities found

Recorded as authoring target findings T-001 to T-004 in `target-findings.json`; the adopter decides each at the end of Stage 11.

## CI

- Existing CI: `.github/workflows/ci.yml` on `pull_request` and `push` to `main`, jobs `lint` (ruff) and `test` (pytest on Ubuntu and macOS, Python 3.11 and 3.13), no secret.
- Merge flow: pull requests into `main`; no merge queue in the files.
- Release flow: none; no tag, publish or deploy workflow.
- Risk profile: three `critical` behaviors (`contract.json`); about 145 calls per development run and 85 per held-out run on the maintainer's Claude subscription, which no workflow holds.
- Tier exits: `pr` 0 with the accepted development baseline; the live set sits on `release` and runs locally before a skill release.
- Hand-off status: the `evaluation-pr` job runs the `pr` tier on every pull request, as in de-ai.
