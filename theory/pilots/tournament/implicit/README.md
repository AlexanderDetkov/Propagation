# Can one tournament inference be done without reasoning?

Follow-up to ../README.md, 2026-12-22. Reasoning off, output restricted to the two names, temperature 0. DeepSeek V4.1 Flash 1214 and Kimi K3.
(GLM-5.3 cannot switch reasoning off.)

implicit.py isolates one step: all of A's results except A-B, plus A's total T. A beat B exactly when T is one more than A's shown wins w. Cells are
balanced so that T alone gives 50% and "more shown wins" gives 25%. A constant answer gives 50%. n = 4, 6, 8 players means 2, 4, 6 results of A to tally.

Accuracy at n = 4 / 6 / 8 (DeepSeek 80-120 items per size, Kimi 60-80; 95% margins up to about 9 and 13 points):

| Condition | DeepSeek | Kimi K3 |
|---|---|---|
| No examples | 55 / 49 / 48 | 63 / 53 / 50 |
| Question first as well | 57 / 47 / 45 | |
| Facts twice | 55 / 49 / 49 | |
| Tally given, no examples | 48 / 52 / 47 | 93 / 73 / 58 |
| 4 examples | 78 / 61 / 50 | 98 / 73 / 67 |
| 16 examples | 83 / 62 / 55 | 95 / 91 / 72 |
| Tally given, 16 examples | 94 / 86 / 81 | 100 / 100 / 100 |
| Writes the tally, then answers (22 tokens, no examples) | 90 / 69 / 61 | 89 / 80 / 81 |
| High reasoning (median 138 tokens) | 100 / 100 / 100 | |

"wl" asks whether A won or lost instead of for a name, and did not help. "count" asks for the tally alone. Its wording is ambiguous (models often return the
total or overcount), so do not read it as counting ability. In the write condition the tally is right in 92-98% (DeepSeek) and 90-91% (Kimi) of answers.

mainshots.py repeats the original eight-player items after 8 worked examples of the same label from other families. Run maintable.py for the table.
DeepSeek stays at chance at every depth and leans fully on the standings (2% / 48% / 88% when the winner finished lower / level / higher).
Kimi K3 reaches 72% [60, 82] at depth 1 and 52-57% from depth 2 on. By row-filling rounds (../explicit) this is softer:
65% [53, 77] at one round, 56%, 47% and 64% at two, three and four, so the drop is not clean. Without examples it is at 55% [44, 68] at depth 1.

These checks were designed after seeing the main result. Many conditions were tried. The Kimi depth-1 result deserves a fresh replication.
