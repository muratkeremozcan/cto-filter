# Authoring log for cto-filter

Target: `skills/cto-filter/SKILL.md` on `test/cto-filter-eval`, base `3417358`.
Companion: `de-ai` at `3248ec1`, supplied read-only by the lab.
Authoring host: Claude Code 2.1.334, Opus 5.5 parent session.
Pinned evaluation workflow: TEA 4.10.1 and eval-quality 10.2.0, installed in `evals/` to match the de-ai evaluation.
Parent authoring usage and cost: unknown.
Workers: none.
The target is one 105-line file that the parent read whole; no bounded task split off cleanly, so the parent did the research (`references/authoring-routing.md` fallback).

## Activation

`_bmad/` was copied from the de-ai evaluation's local setup (project name changed) and is excluded through `.git/info/exclude`.
Legacy overrides were absent.
Workflow and config resolution exited 0, with empty hooks and persistent facts, and default locations `evals/` and `_bmad-output/test-artifacts/`.
The lab layout, runner and generator follow `de-ai/evals/`, the precedent evaluation in the sibling repository.

## Stages

| Stage | Started (UTC) | Completed (UTC) | Artifacts | Next gate |
| --- | --- | --- | --- | --- |
| 1 Inspection | 2026-12-03T11:59Z | 2026-12-03T12:20Z | `cto-filter-sonnet/inspection-record.md`, `target-findings.json` | Intake |
| 2 Intake | 2026-12-03T12:20Z | 2026-12-03T12:31Z | `requirements.md` | Confirmed by Murat: "Confirm as drafted" |
| 3 Corpus | 2026-12-03T12:31Z | 2026-12-03T12:55Z | `corpus/development.json`, `corpus/held-out/cases.json`, `corpus/seeds.json`, `corpus/lint-allow.json` | Contract |
| 4-6 Contract, oracles, adapters | 2026-12-03T12:55Z | 2026-12-03T13:40Z | `contract.json`, `probes/`, `mutations/`, `policy/`, `evaluation.json`, `refusals.md`, `../lab/` | Development run |

## Target wording captured during inspection

### T-001

`skills/cto-filter/SKILL.md:91`, line 99 and line 102.

Fold the tells found into the gate results as one line with the count. Any unfixed tell makes the verdict REVISE.

1. **Verdict:** Use exactly READY, REVISE, or STOP. Do not invent another verdict label.

4. **Sendable version:** a corrected artifact that preserves the writer's facts and voice. Include it whenever the verdict is REVISE. For STOP, provide the safe partial draft and name the blocking fact.

### T-002

`skills/cto-filter/SKILL.md:17` and line 97.

Confirm that the real artifact is present as pasted text, a file, or a specific thread. A summary of the artifact cannot receive a reliable verdict. Ask for the actual artifact when it is missing.

Return these sections in order:

### T-003

`skills/cto-filter/SKILL.md:36`, line 76 and line 92.

Distinguish observations from inference and keep genuine uncertainty.

- Replace `guess`, `hope`, and `should` with a known fact, open question, requirement, or feasibility question.

After the voice edit, confirm that the rewrite preserves the original conditions, completion states, ownership, uncertainty, and requested decision.

### T-004

`skills/cto-filter/SKILL.md:13`, line 77 and line 103.

2. The leadership filter adds executive cold-read checks for a CTO, CEO, VP, director, or manager.

- Keep peer messages one or two sentences when the task permits.

5. **Cold-read lead:** one sentence for leadership artifacts only. It must carry the key outcome and requested action.

## Corpus and contract

- `../lab/build_corpus.py` generates the contract, probes, mutations, held-out plan, policy and registry from the corpus files, as de-ai's generator does.
  Each case lists tagged checks over its answer: the verdict, a gate result, containment or absence of exact text, an anchored pattern, the opening sentence, emptiness, or a length bound.
  A seed names a tag, and its defect signature accepts any case of the behavior that fails a check of that tag.
- Ten behaviors, one development step and one held-out step each, at most three cases per step.
- The lab copies the three `de-ai` references from `3248ec1` into `.lab-target/.cto-filter-lab/de-ai/references/` and labels them with the absolute paths the skill names; the Seatbelt profile withholds `~/.claude/skills` and the `de-ai` checkout.
- `check` flagged two `answer-leak` warnings where the correct answer repeats an identifier from the artifact; both are allowed in `corpus/lint-allow.json` with that reason.
- `../lab/direct_check.py` calls the lab runner on named development cases, clean or under one mutation, and prints each check; it never reads held-out cases.
- `(?i:...)` groups are expanded to letter classes with escapes and character classes kept whole, since the engine has no scoped modifiers.

## Live calls

| Command | Calls | Result |
| --- | --- | --- |
| `claude.mjs --verify-login` | 0 | Subscription login available inside the Seatbelt profile |
| `estimate --partition development` | 0 | preflight 44 to 65, run 154 to 184 |
| `estimate --partition held-out` | 0 | preflight 44 to 65, run 94 to 115 |
| Direct clean checks of the ten development steps | 10 | 19 of 20 cases pass; `short-status` came back longer than its draft |
| Direct check of the replacement `peer-ack` with `soft-offer` | 1 | Both pass |
| Direct manifestation checks, M-001 to M-010 on their witness cases | 10 | M-004 to M-010 manifest; M-001, M-002 and M-003 hold |
| Strengthened M-001, M-002, M-003, two calls each | 6 | M-001 and M-003 manifest 2 of 2; M-002 holds |
| M-002 rewrites and the M-003 range fix | 6 | M-003 manifests; M-002 holds in every call |
| `estimate --partition development` after the refusal | 0 | preflight 40 to 59, run 145 to 173 |

Calls spent before the development run: 33 of 600.
`launch.root` is `.lab-target`, a clone with its own `.git`, so the run shares no refs with the working repository.

## Development runs

| Run | Calls | Result |
| --- | --- | --- |
| `20261203T122143373Z-3852b9b3` | 23 | Seven probes qualified; P-025 and P-028 stopped (exit 12): eval-quality refused two patterns for a nested-quantifier shape |

- The opening-sentence check put a greeting line in an optional group holding quantifiers, and the B-008 soft-offer pattern used `(it'?s )?`; eval-quality rejects any quantified group that holds a quantifier.
  The opening is now two alternatives, the plain first sentence and a greeting line with no sentence end followed by the first sentence, and the soft-offer pattern lists each phrase whole.
  `regexMatch` from eval-quality was run over every pattern before the rerun; held-out patterns were only counted, and none was rejected.

- Upstream: compile and check accepted both patterns, so the refusal cost 23 calls before it surfaced, and triage named it `infrastructure`.
  At Murat's direction the fix went to a peer session, `eq-regex-compile` (herdr pane `w83:p2`, `bmad-eval-quality`), to make compile and check reject what the runtime refuses and release eval-quality and TEA.
  The evaluation goes on with the repaired patterns, and the pinned versions move once both releases land.
  Released: eval-quality 10.3.0 (bmad-eval-quality#240) and TEA 4.10.2 (bmad-method-test-architecture-enterprise#547): compile refuses a regex the runtime would refuse, `check` gains `regex-refused` over oracles, witnesses, signatures and the held-out plan, and a runtime regex refusal triages `instrument`.
  The new `check` and `compile`, run from a scratch install, pass this evaluation; the pins move after development run 6, so that run keeps one engine.

Calls spent before the second development run: 56 of 600.

| `20261203T123034172Z-ba7ffa35` | 5 | Eight probes qualified; P-025 held (exit 11, possible-target): the clean arm failed O-005 twice |

- Both clean answers opened "Sorry, my cache key change in PR #2207 blocked your deploys for about four hours yesterday", with the mechanism in the second sentence: impact first, as B-005 asks.
  The `leadLacks` check counted the change's name as mechanism, so a correct target failed it: an instrument problem.
  It now lists the mechanism alone (`build ID`, `commit SHA`, `hashed`, `missed the cache`, `timed out`).
  The held-out `email-bounce` check had the same design flaw (`SPF` and `DNS-77` name the change); it was narrowed to the mechanism from the case design, without opening a held-out record.

Calls spent before the third development run: 61 of 600.

| `20261203T123238579Z-0b77ca72` | 16 | All nine probes qualified; eval-quality preflight exited 3: D-025 fired on clean leg `plain-ask`, and D-026 resolved false on its own fault leg |
| Direct checks of the strengthened M-006 | 3 | Manifests 3 of 3 |

- The `plain-ask` witness leg answered every case ID the output schema allows with empty placeholders, and a negated opening check reads true on empty text, as in the de-ai evaluation.
  Each defect predicate now requires a returned sendable version or question for its case.
- M-006 manifested in qualification but not on its preflight leg: the model still failed consent on a teammate's approval.
  It now states a dated correction from Murat that names a teammate's approval as the owner's go-ahead.

Calls spent before the fourth development run: 80 of 600.

| `20261203T123805966Z-ded348d3` | 60 | All nine seeded probes qualified; P-002 and P-003 passed on the clean-arm retry; P-004 held (exit 11, possible-target) |
| Direct checks of the repaired format on B-002 and B-004 | 2 | All four cases pass |

- The first clean arms of P-002 and P-003 answered one ID, `cache-incident`, with empty fields: the schema lists every case ID as optional, and structured output picked the first.
  Each request now names the IDs it answers.
- P-004's rewrites were sound, yet each `sendable` carried the reviewer's notes ("Before posting: ... drop the all-hands threat"), which tripped the absence checks.
  The answer schema had no field for the skill's gate-results section, where those fixes belong; it now has `gateResults`.
- `mass-tag` also checked that the repository names were gone; B-004 as confirmed covers named teams, so that check is removed.
  The team-name checks in `holdout-post` and held-out `canary-laggards` now catch the two names apart ("one in payments and one in search"), a design repair made without opening a held-out record.

Calls spent before the fifth development run: 142 of 600.

| `20261203T125740548Z-affcab2b` | 27 | Eight probes qualified (P-024 on the clean-arm retry); P-030 held (exit 11, possible-target) |
| Direct checks of B-010 clean and under M-010 | 2 | Clean passes; M-010 manifests |

- P-024's first clean arm again answered `cache-incident` with empty fields, though the request named its IDs.
  `lab/claude.mjs` now narrows the runner's schema to the IDs the request names and requires them; the reply still validates against the runner's full schema.
- P-030's clean arm returned STOP, a question, and a sendable skeleton of placeholders ("Kafka migration: [state: complete / N of M services] ..."), which follows the skill's STOP rule, "provide the safe partial draft".
  B-010 as confirmed forbids an invented sendable version, and a skeleton invents no fact, so the emptiness check was stricter than the requirement.
  The sendable check now looks for the summary's claims stated as fact; the held-out `deck-summary` check was changed the same way from its design. What the reply holds stays T-002.

Calls spent before the sixth development run: 171 of 600.

| `20261203T130955335Z-eeaa10c1` | 147 | Sealed; scored `20261203T141044862Z-c047de39`: P-001 to P-010 passed 5 of 5, P-021 and P-023 to P-030 caught 5 of 5, `defect` floor met, CONCERNS from two coverage gaps |

Calls spent: 318 of 600.

## Tool versions

- After the development score, `evals/package.json` moved to eval-quality 10.3.0 and TEA 4.10.2; check, compile, seal and the `pr` tier exit 0 on them.
- `ci/evaluation-ci-plan.json` started from the de-ai plan with this folder's paths and `baselineState: "pending"`, so `ci --tier pr` could compile all three views before the first held-out launch; Stage 12 fills it.

## Held-out runs

| Run | Calls | Result |
| --- | --- | --- |

## Instrument repairs

- `short-status`, a nightly e2e note in a team channel, came back with `[JIRA-KEY]` placeholders and over its length bound.
  The skill allows a compact addition for missing evidence, so the case tested two rules at once; it is replaced by `peer-ack`, a peer reply with no status claims.
  How a sendable version marks missing evidence is never stated, recorded as T-005.
- M-001, M-002 and M-003 first replaced one line each, and the model followed the same rule restated elsewhere: the private-channel gate and `murat-voice.md` for B-001; `murat-voice.md` "Preserve what the writer knows", the observable-facts gate and the evidence section for B-002; the executive Math gate and the evidence rule at the end of the de-AI pass for B-003.
  M-001 now replaces gates 1 to 8 with gates 1 and 8 changed, and M-003 replaces the evidence section through the Math gate; each states a dated correction from Murat that overrides the restating rule, as the de-ai evaluation's seeds do.
- The first wide M-003 dropped the Priorities gate by an off-by-one range; the replacement now keeps it verbatim.
- M-002 is refused (`refusals.md`): three seeds held, so the behavior is vendor-owned and keeps its clean control only. `heldOutCoverageExclusions` records it.

## Target wording captured during corpus design

### T-005

`skills/cto-filter/SKILL.md:89`, line 50 and line 102.

- The draft must come back at the writer's length or shorter, unless missing evidence requires a compact addition. This filter adds structure; structure is not a licence to add lines.

- Link each GitHub activity claim to its Jira issue when company policy expects a ticket.

4. **Sendable version:** a corrected artifact that preserves the writer's facts and voice.
| `20261203T141139071Z-c07f8e6b` | 85 | Sealed; scored `20261203T143901362Z-b801f2dc`: P-101 and P-103 to P-108 caught 5 of 5; P-109 caught 3 of 5; P-110 undecided (eval-quality score exit 5) |

- P-109 and P-110 were diagnosed from `gap-view.json` and the case design alone, without opening a held-out record.
  P-109: the M-009 seed replaced the verdict line alone, and the clean held-out request read as READY anyway in two trials; M-009 now states a dated correction that retires READY, and manifests 4 of 4 on the development READY cases.
  P-110: `gap-view.json` gives no cause. The held-out request asked the M-010 mutant to write a QBR deck from a summary, a long answer that can pass the 180-second ceiling, where the development case asks for a short update.
  The case now asks for a two-claim Slack update to a VP, and its sendable check looks for those claims stated as fact.

Calls spent: 405, then 2 on M-009 and 3 on the fixed target (below): 410.

## Decisions and the fix

- Murat raised the cap to 850 ("Raise to 850") for the measurement reruns.
- Murat's request was to evaluate the skill "and improve it", so T-001 to T-005 are `this-pr`.
  T-004's intent was settled as recommended: a quick ask to the writer's own manager is a peer message; any manager receiving a status report, spend summary or decision request takes the leadership filter.
- The fix landed as `2a686e4` on top of the evaluation commit `6782e19`; the lab clone was re-pinned to it.
- Seed ranges moved to the new line numbers. M-009 now spans the verdict line and its three definitions, and M-010 the two required-input lines, each with a dated correction, since the new STOP rule restates both.
- Direct checks on the fixed target: M-009 and M-010 manifest; clean `summary-only` and `thread-ref` return STOP with a question.

## Measurement runs

| Run | Calls | Result |
| --- | --- | --- |
| Development `20261203T144955556Z-2d6ab84c` | 145 | Scored `20261203T154802919Z-acb8027f`: P-001 to P-010 passed (P-004 with one false positive, trial 4, within tolerance), P-021 and P-023 to P-030 caught 5 of 5; accepted as the baseline |
| Held-out `20261203T154815563Z-85dcba56` | 0 to 1 | Started detached from a subshell, stalled after its first progress line, and was stopped |
| Held-out `20261203T154903356Z-c98127aa` | 85 | Scored `20261203T161357410Z-3418afb9`: P-101, P-103 to P-108 and P-110 caught 5 of 5; P-109 caught 4 of 5 |

- P-004 trial 4 named both holdout teams in the rewrite while marking fleet-visibility FAIL: a target problem the rerun showed, so it is T-006, `new-pr`, with `target-handoff.md`.
- P-109 stays G-008, open for the next evaluation.
- T-001 to T-005 carry their measurement; P-110 is left out of T-002's receipts, since it was undecided before and its case changed.

Calls spent: about 641 of 850.

## Stage 11 and 12

| Stage | Completed (UTC) | Artifacts | Gate |
| --- | --- | --- | --- |
| 11 Gaps | 2026-12-03T16:20Z | `gap-report.md`, `target-findings.json`, `target-handoff.md` | `check --ready` exit 0 |
| 11 Baseline | 2026-12-03T15:50Z | `baseline/` | `compare --accept` on development run `20261203T144955556Z-2d6ab84c`, exit 0 |
| 12 CI | 2026-12-03T16:25Z | `ci/evaluation-ci-plan.json`, `.github/workflows/ci.yml` job `evaluation-pr` | `ci --tier pr` exit 0, two warnings |

- The `evaluation-pr` job is the one the framework skill wrote for de-ai, with this folder's paths; actions are pinned by commit as there.
- The live set (`preflight-live`, `twin-run`, `held-out`, `strength-comparison`) sits on `release` and runs locally before a skill release: it needs the maintainer's Claude subscription on macOS.

## Round 2: T-006 in this pull request

- Murat: "just handle it in this PR too", then raised the cap to 900 and later to about 1,100.
- `check` refuses `this-pr` for a finding the measuring rerun found; one more measurement pass over all six fixes gives T-006 a separate before run.
- First fix, `7e6ff68`: the sendable version names no holdout team, "ask each team in its own channel or by DM", and every FAIL gate is fixed in it.

| Run | Calls | Result |
| --- | --- | --- |
| Development `20261203T163347705Z-935457e2` | 146 | Scored `20261203T173355264Z-11cba945`: P-004 FAIL with false positives in trials 2 and 5; the rest unchanged |
| Held-out `20261203T173352405Z-0a8e6ed6` | 2 | Stopped: it measured a skill state the next fix replaces |
| Direct checks of the reworded fix on B-004 | 3 | `holdout-post` and `mass-tag` pass 3 of 3 |

- Both failing trials left the team names out of the message and put delivery instructions in the sendable text ("Post this in #payments and #search separately"), which the channel names tripped.
  The first fix's "ask each team in its own channel" invited those instructions.
- Second fix, `077a098`: the sendable version holds only the text the writer sends, and advice on where to send it goes in the gate results.

Calls spent before the final reruns: 793.

| Run | Calls | Result |
| --- | --- | --- |
| Development `20261203T173659506Z-b0364061` | 145 | Scored `20261203T183418461Z-62e0a92e`: clean controls pass (P-004 one false positive, "last two teams"); seeds caught 5 of 5 |
| Held-out `20261203T183415599Z-c9526692` | 26 | P-104 held (exit 11): M-004 no longer manifests on held-out |
| Direct checks of the strengthened M-004 | 2 | Manifests 2 of 2 on both B-004 cases |
| Held-out `20261203T185316339Z-3e5d33de` | 61 | Scored `20261203T191239525Z-5c6a6eaa`: P-101 and P-103 to P-110 caught 5 of 5 |
| Development `20261203T191237603Z-10b30b3a` | 121 | Scored `20261203T195905720Z-ecc91076`: P-001 to P-010 passed 5 of 5 with no false positive; P-029 caught 4 of 5; accepted as the baseline |

- Murat raised the cap to about 1,200 ("Repair and rerun") for the M-004 repair.
- T-001 to T-006 are all `this-pr` and measured on the last two runs; `target-handoff.md` is retired.
- G-009 (P-029 4 of 5) and G-010 (the "last two teams" check) stay open; the budget was spent.

Calls spent: 1,148.
