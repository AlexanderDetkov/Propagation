# Propagation

How far can a language model follow the consequences of facts it knows?

If Ada is older than Ben and Ben is older than Cleo, can the model tell who is older, Ada or Cleo? We measure accuracy as the chain grows. Each fact in the chain counts as one hop.

![Accuracy approaches chance as chains grow longer for strict order, equivalence and successor relations.](constraints/results/accuracy-average.png)

- [Constraints](constraints/) compares equivalence, strict order and successor relations.
- [Sources](sources/) compares facts recalled from memory, supplied in the prompt, or both.
- [Reasoning](reasoning/) compares direct answers, repeated attempts and written proofs.
- [Theory](theory/) defines entailment and distinguishes chain length from proof depth.

## Reproduce the results

With NumPy and Matplotlib installed, run `python3 reproduce.py`. It checks the saved responses and rebuilds the main figures offline.
