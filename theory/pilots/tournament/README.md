# Propagation depth in round-robin tournaments

Exploratory. Fireworks, accounts/fireworks/models/deepseek-v4p1-flash-1214, temperature 0, 2026-12-22. 988 direct and 494 high-effort calls, all stateless.
It extends [the scaling study](../../../reasoning/scaling/README.md) (chains of temporal comparisons) to a constraint where one step must combine up to four facts.

## Constraint and depth

Eight players, every pair plays once, no draws. Atomic facts are "i beat j" and "i won exactly w matches". K_{t+1} holds every fact entailed by at most
k=4 facts of K_t. Correction: k=4 completes a row only through
the smaller of its wins or losses. A row settled by 4 or more known wins needs 5+ facts, so k=4 calls some plain row fills unreachable.
Entailment is decided over all possible tables. Depth is relative to this vocabulary and k, and it does not allow assumptions.

## Design

48 families. Within a family the table, question, standings and number of clues are fixed. Every prompt gives all eight win totals and 12 of 28 results.
Only the choice of revealed results changes. Labels:

- 0 stated, 1, then n/w for a short or long minimum serial proof at the same depth: 2n (2 steps) 2w (3), 3n (3) 3w (5-6), 4n (4) 4w (6-7), 5 (6-9 steps, 14 families only)
- inf: the clues force the answer but no k=4 proof exists. In 40 of 48 repeated row filling still works if a step may use more facts (explicit/rowdepth.py).
  Smallest sufficient k is 5 (21 items), 6 (18) or more (9)
- und: both winners remain possible

Shortcuts are balanced. The true winner finished below, level with or above the loser in 16 families each. From depth 2 up, the guess "who needs more of
their open matches" favours the wrong player in about half the items. At depth 1 it always favours the right one, by construction. The winner is named first
in half of each label. Direct calls ask both name orders. High-effort calls ask one.

Direct output is restricted by grammar to the two names. Without it about 45% of direct calls began an explanation and hit the cap. Where an unrestricted
answer existed it matched the restricted one in 49 of 51 pilot cases. High effort has a 16,384-token cap. Reasoning text is kept in high.jsonl.

## Checks

test.py compares logic.py with enumeration of every table at n=5 and 6: 3,940 clue sets and 297 minimum proof lengths, no disagreement.
items.py re-derives each of the 494 answers by counting every completion of the table, without using logic.py.

## Findings

Intervals resample whole families.

1. High effort: 445/446 on forced answers, the one miss being a cap hit. That includes 48/48 at depth inf.
2. Direct: 97% on stated results, then 45% [35, 54] on derived ones, already at chance at depth 1 (39% [27, 50]). Accuracy is 24% when the winner finished
   lower, 51% when level and 60% when higher, so answers partly follow the standings.
   Correction: these are zero-shot answers from one model, so they do not show that implicit inference is absent. See implicit/README.md.
   With examples, Kimi K3 answers depth 1 (72%) but not depth 2 and beyond.
3. Tokens rise from a median 538 at depth 1 to 818 at depth 2, then stay near 860-980 through depth 5 and inf. Within families, one more round adds
   84 tokens [42, 130] and one more proof step adds -2 [-28, 25]. Depth explains 10% of the variance.
4. Undetermined questions cost a median 8,896 tokens, more than the inf version of the same question in 47 of 48 families.
5. refute.py assumes the loser won and only completes rows. This reaches a contradiction within 3 rounds in 46 of 48 inf items and in every item of depth 1-5.
   Median tokens are 619, 886 and 968 at 1, 2 and 3 rounds. This was found after seeing the data and explains only 15% of variance, so treat it as a hypothesis.

6. Correction, by row-filling rounds (any number of facts per step): median tokens are 523, 828, 879, 935 and 1,104 at 1-5 rounds, and 1,517 for the 8 items that
   row filling cannot reach (all 8 correct). So the inf result mostly shows that the k=4 limit was too tight, not that the model relies on contradiction.
   Finding 5 remains a fact about the items, not evidence of what the model does. explicit/README.md tests that directly.

## Limits

One model, one table size, one phrasing. High effort is at ceiling. Depth-1 items need 3 or 4 premises (82 of 96 direct calls need 4), against 2 for chains, so the
direct failure at depth 1 may reflect how many facts a step combines. This design does not separate that from the change of domain.
Families needed deep proofs to exist, so win totals are mostly central.

## Files

    python3 test.py 5 3 60 40 1; python3 test.py 6 3 12 30 2; python3 test.py 5 4 25 40 3; python3 test.py 6 4 6 30 4
    python3 analyze.py; python3 effects.py; python3 extra.py; python3 refute.py; python3 figure.py

gen.py (time-limited search, so not exactly repeatable) wrote families.pkl. items.py turns it into items.json. run.py makes the paid calls and resumes.
