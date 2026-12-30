# Temporal experiment A — DeepSeek direct answers

3,794 unique scored completions from the Fireworks chat API, model accounts/fireworks/models/deepseek-v4p1-flash-1214. One user prompt per call. Temperature zero, reasoning_effort none, maximum six tokens, grammar constrained to Y or N or exactly two digits as appropriate. Every returned record stopped normally with zero reported reasoning tokens. A timed-out request was retried. No predictions are imputed.

## Original experiment

The original core.jsonl rows are the 2,304 core trials from the temporal design. Each of 32 random families has two disjoint paths of nine links with shuffled facts. Six support sizes (2, 3, 4, 5, 8 and 9) cross three tasks and four edits. The first arm bit indicates a relevant edit, the second a disconnected edit. Binary labels are balanced per family, task and length. The question asks whether the claims are guaranteed. N for order or a bound indicates uncertainty and N for an exact offset indicates contradiction. The depth of each contrast refers to the entailed member. With pairwise interval intermediates the binary depth is the ceiling of log2 of length. Trials within a family are correlated.

The original task produced 1,536 N responses on the 1,536 numerical items. Those flat curves alone do not tell us whether a model can compute a distance. The order curve fell from 81% to 68% and was not monotone. A matched pair is successful when both a Y and an N are correct before and after a relevant edit while holding the irrelevant edit fixed.

## Exploratory follow-ups

- 192 binary questions. Keep only the two necessary sentences at depth 1, preserving their order and the original wording. Use arms 00 and 10.
- 256 numerical questions. Cross 18 versus 2 facts at depth 1 for the same relevant arms. Ask for the exact separation or largest possible separation. Remove the original threshold. All correct answers have two digits. The direct-number result can also be compared with the original threshold offline, recorded as derived_binary_correct.
- 82 additional order edits. At nine links, reverse the first, middle or last relation along the directed path in the same 32 baseline worlds. Position is along the path from the first queried entity to the second, independent of sentence order. Reuse 14 identical edited prompts and all 32 original baselines. All 96 contrasts are indexed in position-pairs.csv. Four of 32 middle edits, 14 of 32 first edits and 25 of 32 last edits produced both correct answers. This measures successful changes, not marginal accuracy.
- 960 additional relevant-only questions. Extend the two-fact follow-up to longer paths in the same 32 families, using arms 00 and 10. Keep sentence order and omit all off-path facts. Order uses Y/N. Offset and proximity use two-digit numerical answers. Panel B has 1,152 trials after reusing depth 1.

The answer formats and chance levels differ between tasks in panel B. The two numerical tasks use the same observed procedure but different semantics. A proximity bound on a free path can be solved by summing every displayed radius, so errors may reflect arithmetic. Length, depth and numerical difficulty vary together. Depth 2 pools three and four facts. Depth 3 pools five and eight. These exploratory results are model- and prompt-specific. They do not establish a causal role for depth or a learned internal algorithm.

## Files and reproducibility

DeepSeek-A-trials.csv has one row per scored completion including the exact prompt. Filter setting=full and format=binary to recover panel A. Filter setting=short and either task=order or format=number for panel B. The labels signed and bound correspond to offset and proximity. DeepSeek-A-summary.csv contains scores by length and depth, with 95% percentile intervals over 10,000 family-level resamples. Matched_L rows hold the two essential facts and unrelated arm fixed at depth 1. The original paired correctness counts are in paired.csv.

To recompute without API access, use Python 3 with NumPy and ReportLab installed. Run python3 analyze.py then python3 plot.py in this folder. The independent solver recomputes each target from the supplied sentences as a system of difference constraints. For non-entailed items it checks whether a universal guarantee fails. The raw response files omit authentication and request identifiers.

The included run.py supports an optional new live run and requires FIREWORKS_API_KEY and a paid account. Choose a fresh output file with --out to prevent reuse. Prompt files for the five batches are core.jsonl, short.jsonl, numeric.jsonl, positions-new.jsonl and minimal-new.jsonl. Each is passed with --items. The scripts make_control.py, diagnostics.py and minimal.py can regenerate follow-up prompts in that order. Only the prompt field is sent as user content.
