# Three-color propagation

The experiment compares 15 dependency structures from the addition study using the rule that mixing identical colors gives that color, and mixing different colors gives the remaining color. All trials used Fireworks DeepSeek V4.1 Flash 1214, Qwen4 Max or Kimi K3 at temperature zero and reasoning effort none, with the output grammar restricted to red, green or blue. All 7,200 analyzed responses ended normally with zero reported reasoning tokens.

## Data and design

Color-trials.csv contains four stages. The prompts in the CSV are the final user turns. Where applicable, prepend the corresponding chat examples below. Rows repeat prompts across conditions and models, so analysis pairs observations by family. Each model and pattern has 100 families with the same 34 red, 33 green and 33 blue targets. Within a family, the randomly named variables, correct answer, and shuffled line positions are shared. The facts themselves can change. The main prompts contain five assignments and four mixing equations. Input token counts are constant within each model and condition. Ordinary mixing is explicitly described in all prompts.

* base (4,500) uses no demonstrations. The multi-mix comparison is patterns 1–14, or 4,200 answers. Pattern 0 is a separate one-mix check. The first four pilot families are included. A discarded prompt variant using initial letters as answers is in letters/ (540 extra calls, excluded from all scores). It showed strong answer imbalance.
* examples (1,500) uses six fixed, answer-only demonstrations from separate families, three direct mixes and three ordinary two-mix chains. See examples.json. Test patterns are 0, 1, 2, 4 and 7.
* paired (600) uses six fixed answer-only demonstrations including three direct mixes and three cancellation cases, one per output color for each type. See paired-examples.json. The chart shows this follow-up, patterns 0 and 1. All nine facts are present, including the algebraically unnecessary value of the repeated input. No explicit cancellation rule was supplied.
* hidden (600) uses examples.json and omits the assigned color of the repeated variable in pattern 1. Every query has a unique answer under all three possible assignments. Hint 1 explicitly states x * (x * y) = y. Hint 0 omits that identity. Both prompts state that some values are unspecified and the answer is uniquely determined. The extra identity sentence changes prompt length. The intervention is paired within each world.

The follow-ups are exploratory. Instances are matched on target color, naming and presentation, with one fixed demonstration prefix per condition. The confidence intervals summarize variation across the 100 families with the three models kept together. They do not measure uncertainty across new prompt wordings, demonstration sets, model populations or domains.

## Defining complexity

Color-patterns.csv gives measured accuracies in percent for base. In the structure column each pair defines the next output U, V, W or X. For example "ab Ua" means U=a*b, V=U*a. The last output is queried. Written size is the number of mixing equations on the target's dependency tree. Written depth is its height. Inputs counts distinct syntactically relevant leaves. These can differ from the semantic quantities below.

All color assignments are possible before the observed facts are imposed. Support is the fewest original facts sufficient to fix the answer. A single bounded inference may use any k or fewer available facts to imply a new named color assignment. Sk is the minimum number of such applications and Dk is the minimum number of synchronous rounds. The original facts remain available throughout.

measures.py encodes colors as integers modulo 3, where x*y = -x-y. The given colors and equation residuals provide independent coordinates. Each named color is a linear form in these coordinates. A set of premises determines the answer exactly when their forms span the target. For each subset of derived assignments, the script exhausts all combinations of those assignments and counts how many remaining original facts are required. It then performs synchronous closure and shortest derivation search. Unused distractor equations only name sums of two leaves with an unused output. For a distractor value to help prove a relevant fact, its unique residual must be canceled by the defining equation. Those two premises can always be replaced by the two original inputs at no greater cost.

audit.py checks minimum support independently by enumerating assignments on each pattern. Because the constraints are linear, differences from any satisfying assignment give an equivalent homogeneous system. score.py separately verifies all answers with the literal color rule and checks all possible values of the missing input.

## Results

Zero-shot accuracy on multiple written mixes was 33.69%. DeepSeek and Kimi returned blue 86.5% and 84.3% of the time across all base questions. The predictor in Color-scores.csv estimates the probability of a correct answer separately for each model from the other 99 families in the same complexity bin. Brier scores average the squared probability error. The main scope excludes pattern 0. The all scope includes it. The no_shortcuts scope removes main patterns with a shorter three-premise proof than the written formula. No single proposed measure improved the mean main score over a constant. Near-chance accuracy makes this comparison inconclusive.

The paired condition held support at three and both S3 and D3 at one. Accuracy fell from 89.3% on direct mixing to 49.0% on cancellation. The mean paired gap was 40.3 points (family bootstrap 95% interval 33.3 to 47.0). The ordinary two-input rule is supplied, while the cancellation identity must be recognized or the model can evaluate two written mixes. This compares two types of inference with the same minimum semantic cost. It does not identify the model's internal computation. In hidden, explicitly supplying the identity improved accuracy by 17 points on average (95% interval 12 to 22).

## Reproduction

Run python3 score.py and python3 audit.py offline with NumPy. Run python3 plot.py with ReportLab and the macOS Arial fonts specified in that file. The PDF is included. For a fresh paid Fireworks run use an empty directory with only the top-level Python scripts, set FIREWORKS_API_KEY in the environment and run these commands for each MODEL in DeepSeek, Qwen and Kimi. Existing logs are resumed.

    python3 run.py MODEL 100 12
    python3 demos.py MODEL 100 10 main
    python3 matched.py MODEL 100 10
    python3 hidden.py MODEL
