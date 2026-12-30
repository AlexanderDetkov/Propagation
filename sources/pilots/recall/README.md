# Memory and a new fact in context

Which real facts can carry each constraint? `recall.py` checks single facts and two-option questions from memory; `mixed.py` compares memory alone with a new fact in the prompt joined to memory ("Leo picked Jefferson. Whose pick comes one place after Leo's?"). Reasoning off, 60 pairs per cell in both name orders, so treat gaps under about 12 points as noise. `python3 mixed.py show`, `python3 show.py`.

Kimi's "position" rows in `recall-kimi.json` are wrong (forced number format made it answer 1111); `kimi-position-fixed.json` has the correct check, 147 of 147.

**Better examples (`examples.py`, `examples-scores.txt`).** In the [source comparison](../../README.md), memory accuracy stayed flat because models look up a label (country) or date and compare. Fix: match the wrong option on era and field, so only following links helps. Families linked by marriage (equivalence) and teacher to student lines (strict order) then fall with the number of facts, as do unnumbered lists (successor). Body paths, army ranks and order of Bible books stay high at every distance. The family and teacher links were written from memory and still need checking against a source.
