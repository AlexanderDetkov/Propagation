# Strict order and parity on matched worlds

DeepSeek V4.1 Flash via Fireworks (accounts/fireworks/models/deepseek-v4p1-flash-1214). This exploratory test scored 5,000 fresh, independent calls at temperature zero with Y/N output grammar and reasoning disabled. All completions stopped normally and reported zero reasoning tokens. No labels or IDs were sent to the model.

## Design

Each of 50 worlds has 20 people in two paths of nine links. Use the same names, name positions, sentence order, two-group context sentence, queried endpoints and lengths for both constraints within each setting. Names, order of facts, and the direction in which a given fact is expressed are randomized. Query pairs are interior to one path. Each question has a definite answer. There are 100 answers per setting, constraint and length, clustered into 50 worlds. Shared paths and the two complementary questions are correlated observations.

Strict order uses a consistent strict ordering along the queried path. The unused path reverses one link. For parity, same and different are encoded as 0 and 1 and compose by XOR. Random edge labels are balanced so the endpoint relation at each length is same for 25 worlds and different for 25. Each pair has two separate prompts, with complementary predicates rather than swapping names. This is necessary because group membership is symmetric. The model never sees the other answer.

| Setting | Order | Two groups |
|---|---|---|
| School | Older or younger | Classrooms |
| Company | Joined earlier or later | Offices |
| Sports | Finished earlier or later | Teams |
| Travel | Arrived earlier or later | Buses |
| Conference | Registered earlier or later | Sessions |

Depth is the minimum number of parallel binary compositions of pairwise relations. Treat the two orientations of an edge as the same atomic information. Depth 0 is a directly stated pair, allowing reversed phrasing or its complement. Paths of 2, 3, 5 and 7 edges have depths 1, 2, 3 and 3. The first three depth cells each contain 500 responses per constraint and the last contains 1,000. Depth 3 pools lengths 5 and 7. These data cannot isolate depth from length.

## Estimands

At each depth, calculate accuracy in each of the ten cells. The between-constraint variance is the population variance of the two means across settings. The within-constraint variance is the average of the two population variances across the five settings. Variances use squared percentage points. The final row of variance.csv averages each variance equally over depths 1 to 3 and divides those averages. Depth 0 is reported separately as the direct baseline. The gap is mean order accuracy minus mean parity accuracy. Intervals use the 2.5th and 97.5th percentiles of 10,000 bootstrap samples of 50 worlds with replacement. All settings, questions, depths and constraints stay together within a resampled world. These intervals describe sampling of worlds for the fixed templates and model.

The estimated between/within ratio is 2.09. The 95% interval for the difference of variances includes zero. The ratio is descriptive, and the small within-setting differences may reflect sampling noise. The more stable comparison is the average accuracy gap of 5.83 percentage points over depths 1–3. At five links parity leads by 1.6 points, and at seven links order leads by 9.8. Long prompts often elicit N. Prompt lengths differ, averaging 144.3 input tokens for order and 187.6 for parity. The contrast includes the wording and behavior of these tasks. It does not isolate a context-independent property of the inference rules.

## Files

- Order-parity.pdf and Order-parity.png contain the figure.
- Order-parity-trials.csv contains the exact prompts, answers, labels and usage.
- accuracy.csv gives scores by length and by depth for each setting and overall.
- variance.csv contains the variance components and paired intervals.
- Run python3 results.py to reproduce the analysis offline with NumPy, and python3 plot.py to rebuild the PDF with ReportLab. The Python scripts expect to run in the extracted folder.
- make.py rebuilds the prompts and verifies all paths from the rendered statements. run.py is optional and uses FIREWORKS_API_KEY for paid inference. It resumes the included results by default. Select a fresh output path with --out to run new calls.
