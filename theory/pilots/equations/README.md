# Equation puzzles: depth against amount of work (2026-12-22)

n+1 given numbers and n equations, each quantity a sum or difference of two others; one value is asked for. The equations form a binary tree of height h. Under the definition in `../../formulation.tex` (background = arithmetic, observations = the given numbers and equations, vocabulary = values), depth at k=3 equals h, depth at k=2 is infinite, and support is 2n+1 (`test.py` checks this from the definition). Within a family, every shape has the same given numbers, names, answer, number of minus signs and line layout. All values stay in 1–20.

Model: `deepseek-v4p1-flash-1214`, temperature 0. Without reasoning, output is restricted to a number, or to `name = number`.

| Equations | No reasoning, 8 examples | One value per call, model picks | One value per call, step picked by rule | Full reasoning |
|---|---|---|---|---|
| 1 | 100% | 100% | 100% | 100% |
| 2 | 94% | 100% | 100% | 100% |
| 3 | 65% | 100% | 100% | 100% |
| 4 | 23% | 100% | 100% | 100% |
| 5 | 16% | 97% | 100% | 100% |
| 7 | 5% | 70% | 97% | 100% |
| 15 | 4% | 8% | 70% | 100% |

- **Amount of work, not depth, sets the limit without reasoning.** At depth 3, going from 3 to 4 to 5 equations gives 63/25/14%. At 5 equations, depth 3/4/5 gives 14/18/17%. With the list fixed at 15 or 31 lines and only r equations unsolved, accuracy follows r (100/95/71/27/11% and 100/98/66/25/10%).
- **Shape has a smaller effect that depth does not capture.** Tree minus line, sizes 3–5: +2 [-2,6] shuffled, +14 [10,18] with premises listed first, +9 [5,13] with premises listed last; +21 [12,30] with 4 unsolved equations in a long list. But with 4 equations at depth 3 and premises first, one shape scores 76% and another 47%, the same as the depth-4 line (48%).
- **One changed number.** In 7-equation lines its pull on the answer (right-way minus wrong-way moves) falls from +0.54 at distance 1 to about 0 from distance 5. Averaged over inputs, trees and lines are alike (+0.16, +0.20).
- **One value per call.** With 8 examples the model calculates a solvable step correctly 99.7% of the time or better, but picks a solvable one only 84% (7 equations) and 51% (15) of the time. This is where depth shows: at 7 equations, 96% for trees and 48% for lines. A line has only one solvable equation at a time. With the step picked by rule the gap is 0 [-6,6].
- **Full reasoning.** 1,824/1,824. Tokens follow the number of equations (R² 0.94; depth alone 0.60). Lines cost slightly more than trees (436 against 370 tokens at 15 equations). Of 13,508 stated conclusions that could be checked, 13,504 come after their inputs; the exceptions read by hand are misparsed notation.

## Without worked examples (same day)

Full reasoning never had examples. For the rest:

| Equations | No reasoning | One value per call, model picks | One value per call, step picked by rule |
|---|---|---|---|
| 2 | 76% | 96% | 98% |
| 3 | 27% | 92% | 96% |
| 4 | 13% | 75% | 94% |
| 5 | 11% | 42% | 86% |
| 7 | 4% | 14% | 81% |
| 15 | 5% | 6% | 49% |

- Depth has no detectable effect without reasoning in any line order (tree minus line about 0; per-depth log-odds -0.04, -0.06, -0.10, all intervals include 0). The number of equations does.
- List length now matters: with 2 unsolved equations, 76% in the 5-line list, 39% in 15 lines, 54% in 31.
- A changed number has a weak pull with no clear trend by distance (+0.18 at distance 1, +0.08 at 7).
- **Format matters.** The per-call columns replace a solved equation by its value (`iterate0r`, `guided0r`). In the original format the value was added while its equation stayed; without examples that gave 47% and 58% at 3 equations. All 45 failed last steps checked (2-3 equations) came right as a plain question with the replacement, 19 of 45 as a plain question without it. With 8 examples the original format works, so the main table stands.

`noexamples.py` prints the comparison (`results-noexamples.txt`; it covers the original format only).

Limits: one model; amount of work and support are tied here (2n+1), so this does not separate them; sizes 7 and 15 are at floor without reasoning; in lines, the last equation leaves fewer possible answers, which favours lines; the one-value-per-call runs restrict output to quantities without a value yet; those runs use 48 families, others 96–240.

Files: `gen.py` puzzles, `test.py` checks, `run.py` main conditions, `extra.py` long lists and changed numbers, `stats.py`, `more.py`, `steps.py`, `trace2.py` analysis (`trace.py` and section E of `more.py` use an older, less reliable trace parser), `results.txt` all tables, `figure.py`. Order: `gen.py`, `test.py`, `run.py <condition> <workers> 0 240` (0 96 for high, 0 48 for iterate, iterate8, guided), `extra.py filled|nudge <workers>`.
