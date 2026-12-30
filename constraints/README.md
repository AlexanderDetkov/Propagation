# Which constraints propagate, and how far?

We give the model 38 shuffled facts about 40 people arranged in two chains. It chooses between two names without reasoning mode. We repeat each question in both name orders and use three semantic settings per constraint.

| Constraint | Example fact | Question |
|---|---|---|
| Equivalence | Leo and Finn are in the same class. | Who is in the same class as Leo, Paul or Kate? |
| Strict order | Leo is older than Finn. | Who is older, Leo or Paul? |
| Successor | Finn finished one place behind Leo. | Who finished three places behind Leo, Paul or Kate? |

![Accuracy versus target path length by constraint](results/accuracy-average.png)

| Target path length | 1 | 2 | 3 | 4 | 5 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| Binary depth of the path relation | 0 | 1 | 2 | 2 | 3 | 3 |
| Equivalence | 99.7% | 94.1% | 75.5% | 60.8% | 53.6% | 51.1% |
| Strict order | 92.7% | 78.2% | 63.5% | 53.2% | 52.7% | 51.3% |
| Successor | 88.9% | 72.9% | 52.9% | 47.0% | 49.4% | 49.0% |

Each model receives equal weight. DeepSeek V4.1 Flash and HY4 Flash each answered on 400 worlds. Kimi K3 answered on the first 200. The [model breakdown](results/accuracy.png) shows a particularly large difference on equivalence. Across lengths 2–7 sampled here, the [between-constraint variance](results/variance.csv) averaged 13.35 times the within-constraint variance across settings. The templates and choice construction also vary between constraints.

**Two limits matter.** Equivalence scores the candidate connected by the stated facts. The other candidate's membership is unknown. For successor, a distractor one step short can sometimes be eliminated early. The table reports the depth of the target relation. A forced choice can require less evidence. See [distractor distance](results/successor.csv) and [answer order](results/option_order.csv).

## Follow-ups

| Study | What changes |
|---|---|
| [Equivalence](pilots/equivalence/README.md) | Position of copied values and unrelated facts |
| [Strict order](pilots/strict-order/README.md) | Wording across five settings |
| [Parity](pilots/parity/README.md) | Same and different links between two groups |
| [Spatial alignment](pilots/spatial-alignment/README.md) | Compose two-dimensional displacements |
| [Temporal offsets](pilots/time-offsets/README.md) | Compare exact differences and upper bounds |
| [Unsigned distance](pilots/unsigned-distance/README.md) | Combine ambiguous distance constraints |

## Files

[experiment.py](experiment.py) generates and scores worlds. [audit.py](audit.py) independently checks the rendered questions and all 108,000 responses in `data/`, then bootstraps whole worlds. [Accuracy and intervals](results/accuracy.csv) are percentages. Run `python3 audit.py` in this directory to rebuild the tables. Use `python3 experiment.py plot` and `python3 experiment.py average` for figures. Only `run` calls the provider.
