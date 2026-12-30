# How does the source of the facts affect propagation?

We test the same three constraint families with real and invented entities. Each question offers two alternatives. The model answers directly.

| Source | Entities | Facts supplied | What the comparison measures |
|---|---|---:|---|
| Memory | Real | 0 | What the model can already answer |
| Context | Invented | 38 | Use of a newly supplied world |
| Both | Real | 38 | Existing knowledge with supporting text |

![Accuracy by source and constraint](results/accuracy.png)

**Memory is a behavioral measurement.** We have no record of which examples appeared in training. A model might retrieve a common label or compare known dates. The horizontal axis gives the distance in our reference chain. It cannot identify a proof used during pretraining.

Memory and Both use the same questions. Context replaces the entities, so it also changes familiarity. The three settings for equivalence use cities, countries and athletes. Strict order and successor use presidents, elements and films.

The comparisons cover **48,600 responses**. [Accuracy by length](results/accuracy.csv) and [distinct prompt counts](results/sources.csv) keep the models separate. [experiment.py](experiment.py) generates the questions and figures. [audit.py](audit.py) checks that each answer matches its question and that paired questions align.

## Follow-ups

- [Historical timelines](pilots/timelines/DeepSeek-timelines.csv) compare lifetimes from memory.
- [Recall probes](pilots/recall/README.md) test individual facts and a new fact combined with memory.
- [Relational paths](pilots/relations/README.md) compare teachers and rivers with different distractors.
- [Temporal study design](pilots/temporal-design/README.md) includes train and evaluation splits for controlled exposure.

Controlled pretraining, fine-tuning and prompt baking remain open comparisons. The temporal splits are prepared materials.
