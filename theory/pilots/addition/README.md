# Direct answers on matched addition trees

Fireworks DeepSeek V4.1 Flash 1214. Temperature 0, reasoning effort none, maximum six output tokens, no examples or prior turns. The provider reported 76 input tokens and zero reasoning tokens on every call. We included 20 pilot families in the 512 families. All 2,044 completed answers were numbers. Four nonnumeric length stops (one fork, three chains) count as wrong. No retries for wrong answers.

Each family draws four distinct numbers a,b,c,d from 1 to 20 with e=a+b and f=c+d, rejecting any collision among the six values. All six are given as independent named constants. The relationships defining e and f are never stated. Each prompt contains these constants and three shuffled addition equations. Each family shares random labels, line order, operand flips, given numbers, target name, correct answer and input length. The following expressions omit irrelevant equations and describe the query tree up to operand order.

| Case | Target | Required additions | Rounds |
|---|---|---:|---:|
| one | e+f | 1 | 1 |
| two | (a+b)+f | 2 | 2 |
| fork | (a+b)+(c+d) | 3 | 2 |
| chain | ((a+b)+c)+d | 3 | 3 |

The rule evaluates one named sum once both inputs are known. The depth is the minimum number of parallel rounds under this rule. Size counts required addition equations. These quantities refer to the written dependency graph. Addition admits regrouping and the matching procedure creates incidental numerical shortcuts. Performance cannot establish the model's internal computation. Size is tied here to the number of relevant facts (2S+1) and to how many lines are irrelevant. Changing depth at size three also changes tree shape. This small design tests whether each measure suffices alone.

The two contrasts use within-family differences of exact-match indicators. Intervals are approximate 95% normal intervals across the 512 paired differences. The comparison of Brier scores uses a leave-one-family-out estimate of the empirical accuracy in the appropriate bin, weighting all four cases equally. The small differences are descriptive. Held-out families contain the same four types of questions. No generalization to unseen types is implied.

Run python3 analyze.py in the unpacked folder to verify the prompts from seeds, parse every graph independently, reproduce the CSV and print statistics without API calls. Run python3 figure.py with ReportLab and macOS Arial fonts to rebuild the vector figure. In an empty directory with only the Python files, python3 experiment.py 512 makes paid Fireworks requests with FIREWORKS_API_KEY from the environment. Existing rows in direct.jsonl are skipped.
