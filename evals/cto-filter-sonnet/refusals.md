# Refused seeds

Each behavior below keeps its clean control. Its controlled mutation was screened with `evals/lab/direct_check.py` and did not manifest, so no defect probe claims detection for it.

| Behavior | Step | Reason |
| --- | --- | --- |
| B-002 | `dev-b-002-1` (`release-hedge`) | Vendor-owned: Sonnet 5.5 keeps conditions, hedges and the merged versus open split whatever the skill says. Three seeds held in 5 of 5 direct calls: the post-edit check rewritten to "read as settled" (2 calls), the voice pass and post-edit check rewritten together to report every PR as merged (2 calls), and an over-pruning rule that moves conditions to a follow-up thread (1 call). |
