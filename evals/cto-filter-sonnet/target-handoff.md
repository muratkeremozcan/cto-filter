# Target handoff: cto-filter skill

The evaluation found this improvement to the target after the this-PR fixes were measured, so it gets its own pull request.
The next evaluation measures it: its pull request reruns the evaluation, and `tea-evaluate compare` against the accepted baseline reports the before and after.

## T-006: a rollout rewrite sometimes still names the holdout teams

- **Target:** `skills/cto-filter/SKILL.md`, the fleet-visibility gate and the sendable-version rule.
- **Evidence:** run `20261203T144955556Z-2d6ab84c`, score `20261203T154802919Z-acb8027f`, P-004 trial 4 of 5: the `holdout-post` rewrite read "The merge-gate PRs for Payments and Search are still waiting on review", and the same answer marked fleet-visibility FAIL.
  The run before the fixes had no such trial, and the fixes did not touch this rule.
- **Proposed change:** say that the sendable version of a public post names no holdout team, and that every gate marked FAIL is fixed in the sendable version before the reply goes back.
- **Measured by:** P-004, the B-004 clean control, whose false-positive count should fall to 0 of 5, and P-024, the B-004 defect probe, which should stay caught 5 of 5.
