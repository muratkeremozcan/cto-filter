# cto-filter evaluation

The 33 behavioral cases come from the TEA development and held-out corpora. `build_cases.py`
uses role labels in place of personal names and translates the TEA checks for plain-text replies.
`[behavior]` checks score the sendable draft and review decisions. `[contract]` checks score
the verdict labels and section layout. The bare model gets the same request as the skill arm.

The trigger suite tests cto-filter alone. The routing matrix uses all 74 descriptions discovered
under the local Claude skills directory. Its eight held-out queries were frozen before the first
run and excluded from the decision about changing the description.

## Results

Each measured case or query has three attempts.

| Measurement | Before | After |
| --- | --- | --- |
| Baseline, Codex behavior checks | Bare 320/420 (76%) | Skill 377/420 (90%) |
| Baseline, Codex reply contract | Bare 15/165 (9%) | Skill 125/165 (76%) |
| Routing with all installed skills, Claude Opus 5.5 | 18/20 | Same description |
| Held-out routing, Claude Opus 5.5 | 6/8 | Same description |
| Single-skill trigger, Claude Opus 5.5 | 18/18 measured, 2 unmeasured | Same description |
| Single-skill trigger, Codex GPT-6.2 Sol | 18/20 | Same description |
| Round 1, Codex behavior checks on eight cases | 101/114 | 100/114, edit discarded |
| Round 2, audited timing, direction, and scope in five cases | 9/15 | 12/15 |
| Round 2, Codex behavior checks on the same five cases | 80/87 | 78/87 |

Claude reached its weekly quota after routing finished. The Opus baseline completed 93 of 198
attempts and the Opus variant completed 14 of 48. Both lost the comparison arm. The two
unfinished trigger queries each lost all three attempts. Those interrupted comparisons have
no aggregate score. The GPT-6.2 Sol fallback reports its own scores. GPT-6 Luna graded those
responses with their arm labels removed.

## Candidate edits

1. **Keep proposed actions outside the draft.** The initial Opus outputs added deadlines,
   follow-ups, and an executive ask the writer had never made. The edit put proposals in gate
   results and unsupported claims in evidence gaps. In the complete Codex comparison, both arms
   avoided invented hard deadlines, executive asks, and promises. The candidate dropped the
   anonymous three-repository count twice, and the prior skill preserved it in all three drafts.
   The edit was discarded.
2. **Keep source wording where direction, timing, or scope is unspecified.** Both arms in the
   first round repeatedly turned “Kafka migration” into a migration *to* Kafka. The input
   specified progress and left direction open. The retained edit preserved that ambiguity in
   one of three drafts, up from zero. It also kept Q3 scoped to tooling spend in two of three
   drafts, up from zero. The release, flag rollout, and incident controls retained their facts
   in all 18 drafts across both arms.

## Open findings

- The training matrix had two `missed` results. The slides-from-text request loaded nothing in
  three attempts, as did one ADR request labeled bmad-agent-architect. Cto-filter passed all ten
  of its training queries.
- The held-out matrix had two `missed` results. The incident-thread review loaded cto-filter once
  in three attempts, and the slide-deck request loaded slides-from-text zero times. Neither query
  loaded a competing skill at the threshold.
- In the Opus single-skill run, the architecture-writing query and the ownership-consent
  definition each made one genuine cto-filter Skill call in three attempts. The matrix results
  agreed with the Skill calls on all 60 training attempts.
- In the Codex single-skill run, the same architecture and ownership-consent queries loaded the
  skill in two attempts each. A voice-only email trim loaded it once. The transcripts show a
  chosen skill read in each of those attempts.
- The repository-consent fixtures establish who approved the change and leave separate owner
  consent uncertain. An UNKNOWN gate can be a defensible answer even when a TEA-derived check
  asks for FAIL. The verdict and the reasoning about consent are more useful signals for that case.
  The two missing-consent cases require STOP. Rescoring that verdict against the saved replies
  found one skill reply that returned REVISE and three bare replies that had passed without a verdict.
- A mutation check changed the remaining migration schedule from next month to next quarter
  in a copy of one reply. The grader passed the original and failed the altered sentence.
- The judge was inconsistent on matched paraphrases. For example, it sometimes rejected
  “My estimate ... around 6 p.m.” even though the original says “I'm guessing ... around 6pm”
  and the same judge accepted the wording in the other arm. It also rejected “below 0.5%”
  for “under 0.5%” in round two. The variant decisions use visible draft evidence alongside
  the aggregate scores.
- One round-two draft preserved the Kafka migration's unspecified direction and then added
  “to Kafka” in the separate cold-read lead. Counting both copyable sections, round two
  improved from 9/15 to 11/15.
- A second audit that also marked added soak end dates and shifts in forecast wording found
  an overall change from 7/15 to 9/15. The release case still merits care in both arms.

## Rerun

Run these commands at the repository root with bmad-eval installed under `~/.claude/skills`.
The Claude harnesses require a local Claude login and preserve both `--strict-mcp-config` and
`ENABLE_CLAUDEAI_MCP_SERVERS=false`. The behavior harness stages the three de-ai references
used by cto-filter and limits Claude to read-only tools. The checked-in routing harness exposes
only the Skill tool. The historical Claude routing used the reference harness with its default
tool list, and all recorded tool calls were Skill calls. The restricted smoke test confirmed
the tool list and zero MCP servers before the quota blocked a reply.

The Codex fallback uses a fresh configuration, read-only sandbox, and disabled apps, plugins,
and web search. Its smoke test confirmed an empty MCP configuration. All drafts and tickets
are fictional fixtures. Run folders land in the ignored `.eval-results/` directory.

```bash
python3 evals/cto-filter/build_cases.py
runner=~/.claude/skills/bmad-eval/scripts
routing=evals/suites/cto-filter-routing
fixtures=evals/cto-filter

uv run "$runner/run_triggers.py" --skill-path skills/cto-filter \
  --queries "$fixtures/triggers.json" --harness "$fixtures/routing-harness.json" \
  --output-dir .eval-results --runs-per-query 3

for queries in trigger-matrix.json trigger-matrix-heldout.json; do
  uv run "$runner/run_matrix.py" --skills ~/.claude/skills --queries "$routing/$queries" \
    --harness "$fixtures/routing-harness.json" --project-root . --output-dir .eval-results \
    --runs-per-query 3
done

uv run "$runner/run_evals.py" --skill-path skills/cto-filter --cases "$fixtures/cases.json" \
  --harness "$fixtures/harness.json" --output-dir .eval-results --label cto-filter-baseline \
  --mode baseline --runs 3 --read-only
```

Use `--harness evals/cto-filter/codex-harness.json` to run the same cases through Codex.

To repeat the retained comparison, stage the prior skill at its original discovery name.

```bash
prior=.eval-results/reproduce-prior/cto-filter
mkdir -p "$prior"
git show 5bef6b7:skills/cto-filter/SKILL.md > "$prior/SKILL.md"

uv run "$runner/run_evals.py" --skill-path skills/cto-filter --cases "$fixtures/cases.json" \
  --variant-path "$prior" --harness "$fixtures/codex-harness.json" --output-dir .eval-results \
  --project-root . --label cto-filter-codex-scope --mode variant --runs 3 --read-only \
  --case-ids vp-migration-done,release-hedge,migration-lock,flag-rollout,cto-spend

run_dir=.eval-results/20261203-181530-cto-filter-codex-scope
uv run --no-project --python 3.11 "$fixtures/grade_run.py" "$run_dir" --judge codex --follow
```

Set `run_dir` to the folder printed by the runner when grading a fresh run.

## Run folders

| Run | Folder under `.eval-results/` |
| --- | --- |
| Claude connector proof | `20261203-180019-cto-filter-triggers` |
| Claude trigger, interrupted | `20261203-180251-cto-filter-triggers` |
| Claude training matrix | `20261203-180252-trigger-matrix-2` |
| Claude held-out matrix | `20261203-180252-trigger-matrix` |
| Claude baseline, interrupted | `20261203-180141-cto-filter-baseline` |
| Claude variant, interrupted | `20261203-180423-cto-filter-fidelity` |
| Claude Skill-only harness proof | `20261203-182117-cto-filter-triggers` |
| Codex connector proof | `20261203-180628-cto-filter-triggers` |
| Codex trigger | `20261203-180655-cto-filter-triggers` |
| Codex baseline | `20261203-180655-cto-filter-codex-baseline` |
| Codex variant, round 1 | `20261203-180655-cto-filter-codex-fidelity` |
| Codex variant, round 2 | `20261203-181530-cto-filter-codex-scope` |
