# What counts as propagation?

Given observations $K$ and constraints $\mathcal C$, a fact follows if it holds in every compatible world. Fix a vocabulary of admissible facts. In one parallel round, add every fact implied by at most $k$ facts already available.

| Measure | Question |
|---|---|
| Support | How many original observations are necessary at minimum? |
| Integration width | What is the smallest number of premises per step that permits a derivation? |
| Proof depth | At a fixed width, how many parallel rounds are needed? |

For strict order with arbitrary pairwise comparisons available, a path of $L$ links has binary depth $\lceil\log_2 L\rceil$. The directly observed link has depth zero. The same formula applies to composed successor offsets when arbitrary offsets can be intermediate facts.

[Formalization](formulation.pdf) · [Source](formulation.tex) · [Original research program](program.pdf) · [Source](program.tex) · [Order verification](verify_order.py)

## Experiments on complexity

[Addition](pilots/addition/README.md), [equations](pilots/equations/README.md) and [matched structures](pilots/complexity/README.md) compare depth, support and proof size. [Color mixing](pilots/color-mixing/README.md) tests cancellation. [Tournaments](pilots/tournament/README.md) separate global entailment from local derivability.
