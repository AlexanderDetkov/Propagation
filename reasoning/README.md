# Can repeated direct calls explain the gains from reasoning?

DeepSeek V4.1 Flash saw the same 32 shuffled timelines, each with 64 events. Each timeline gives seven questions, one at each depth. A direct answer and a high-reasoning answer use the same question text.

![Accuracy by binary proof depth](results/accuracy.png)

| Method | Correct answers | What changes |
|---|---:|---|
| Direct | 138 / 224 | One answer, reasoning disabled |
| Iterated timeline | 172 / 224 | Build a timeline in eight calls, then answer with it |
| Timeline + positions | 207 / 224 | Number the reconstructed list and ask for both positions before answering |
| High reasoning | 219 / 224 | One call with reasoning enabled |

The decomposition helps. The conditions use unequal numbers of calls and tokens. They do not establish that reasoning follows the same steps.

## Evidence

- [Direct baseline](direct/DeepSeek-depth.csv) contains the questions, labels and model responses.
- [Paired comparison](comparison/README.md) details the methods and controls.
- [Written proofs](proofs/README.md) test whether each explicit intermediate comparison follows from earlier facts.
- [Scaling](scaling/README.md) varies world size and measures token use and saturation.

[Results by depth](results/accuracy.csv) are percentages. [summarize.py](summarize.py) rebuilds the overview from the paired trial file. The root reproduction command also checks the timelines and written proofs.
