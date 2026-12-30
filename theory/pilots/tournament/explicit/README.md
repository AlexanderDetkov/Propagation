# How does explicit reasoning solve the tournaments?

Follow-up to ../README.md, 2026-12-22. Uses the 397 saved high-effort traces on forced, unstated answers (DeepSeek V4.1 Flash 1214, all answered correctly).

## Method

- extract.py: Kimi K3 lists each trace's conclusions in order, with verbatim quotes. 4,472 match results (99.7% true, 99.6% of quotes located) and 1,602
  counting facts such as "L beats exactly one of A, G" (99.0% true).
- rowdepth.py: depth where one round fills every row already settled by its win total, however many facts that takes.
- cut.py: resumes the model from its own trace, cut N sentences before the answer is first stated, closes the thought and forces one of the two names
  (4,764 calls). The rebuilt prompt matched the original token count in the case checked.
- lastsentence.py: the same, cut right before the words that state the answer. justify.py: how each trace justifies its answer, as labelled by Kimi K3.

## Findings

1. Small steps. 96.5% of 3,966 conclusions written up to the answer are exactly one row fill away from the clues plus what was already written. In 347 of 397
   traces every step is one row fill. The answer itself is one row fill away in 369 of 396.
2. No silent look-ahead. A forced answer is at 38-44% from 20 sentences to 1 sentence before the answer is stated, 61% [55, 68] just before that sentence, and 96%
   just after. One full sentence or more before it, accuracy is 37% [29, 46] even when only one row fill is left. So the silent unit is smaller than a round.
3. The last comparison can be silent. Where the conclusion opens its sentence, so the tally is already written, accuracy is 76% [69, 84] (n=255).
4. It sweeps instead of aiming. Traces write a median 3 times as many results as the shortest proof needs. The first new result comes 41% of the way in,
   after copying the clues in shorthand and tallying a first row.
5. Cost follows what is written: about 350 tokens plus 31 per conclusion (R2 0.40), against R2 0.12 for depth. This is correlational.

## Limits

One model. Sentence cuts are a coarse clock. A forced answer may miss knowledge the model holds but cannot report at that point. Labels in justify.py were spot-checked only.
Row filling and the cut analysis were chosen after seeing the traces.
