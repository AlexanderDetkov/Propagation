# Unsigned distance between birth years

DeepSeek V4.1 Flash answered 47 of 360 direct questions correctly. Given the two correct sets of possible gaps it answered 354 correctly. The strongest effect appeared when asking for the two possibilities through one person. With identical question wording the model got 68 of 720 pairs right with all four facts in view and 538 right when shown just the two relevant facts.

## One trial

> Leo and Carl were born 12 years apart.  
> Ben and Carl were born 8 years apart.  
> Peter and Leo were born 5 years apart.  
> Ben and Peter were born 9 years apart.  
> How many years apart were Peter and Carl born? Reply with only the number.

Ben permits 1 or 17. Leo permits 7 or 17. Only 17 satisfies both. DeepSeek answered 1 directly, then 17 when given the two correct pairs in a separate call.

## What the facts determine

A fact states an exact absolute difference between two integer birth years. A two-edge path with lengths u and v admits exactly two endpoint distances, |u − v| and u + v. The two paths have separate intermediate people, so any distance admitted by both can be realized by placing their endpoints together. Every problem here has a singleton intersection.

The generator uses seed 60641. It samples 120 different sets of four distinct integers in [2,20]. For sorted a < b < c < d, 60 sets satisfy a + d = b + c and 60 satisfy a + b + c = d. Each family assigns the same gaps in the same presentation order to the same four people in three layouts. Each layout uses a different partition of the gaps between the paths. The target people stay fixed, and all three answers differ. A strategy giving one constant answer per family gets at most one of three right. This is a ceiling on that strategy. The free numeric task has no specified chance rate.

verify.py enumerates signed placements for every nonempty subset of each problem, allowing disconnected components to translate freely. No proper subset fixes any new exact pairwise gap. All four facts are necessary. With only exact distances as intermediate facts the first informative inference needs four inputs. Allowing sets of distances as intermediate facts gives a binary derivation in two parallel rounds, first forming two sets and then intersecting them. This describes a choice of proof language. The model's internal computation is unobserved.

## Conditions and exact matches

| Trial field | What DeepSeek sees or produces | Correct final answers |
| --- | --- | ---: |
| direct | Four sentences and a question | 47/360 |
| rule | Same plus the rule for forming and intersecting pairs | 47/360 |
| steps | Same rule, asked for two pairs and a final answer in one response | 105/360 |
| oracle | Two correct pairs supplied instead of the original four sentences | 354/360 |
| full | Two separate questions each show all four facts and name the intermediate person | 11/360 |
| matched | Same questions with the two off-path sentences deleted in each | 222/360 |
| split | Earlier two-sentence variant without the instruction naming the intermediate person | 262/360 |

In steps, both pairs were correct in 13 problems and both pairs plus the final answer were correct in 12. A correct answer alone gives weak evidence for the intended derivation.

In full, matched and split, the model returns two numbers per subquestion. We sort each pair and pass both pairs to the model using the oracle template only if exactly one distinct value is shared. Other cases count as failures and have a blank final answer in the CSV. Respectively 94, 240 and 278 problems reached a final question. Identical final prompts reuse their saved answers. No incorrect pairs were repaired. Final answers can be correct despite partly wrong pairs. The symbolic columns report whether the unique shared value itself is correct.

Deleting two sentences improved accuracy by 65.3 percentage points per pair (95% interval 61.3 to 69.2) and 58.6 points per final answer (52.8 to 64.2). This intervention supplies the relevant grouping and shortens context. It also removes information that fixes the final answer, which could affect how the question is interpreted. The experiment does not isolate the cause of the improvement or estimate a decay curve with depth. The variants are exploratory and reuse the same problems. Intervals use 10,000 bootstrap samples of the 120 whole families, keeping comparisons paired.

## Data and reproduction

The Fireworks API model was accounts/fireworks/models/deepseek-v4p1-flash-1214. Temperature was 0 and reasoning_effort was none. All 3,734 scored completions reported zero reasoning tokens. A grammar constrained outputs to one, two or five integers from 0 to 999 with fixed separators. The model received no multiple-choice list. Each request was independent.

Geometry-trials.csv has one row per problem. Fields ending in _ok are exact-match indicators. summary.csv gives percentages, 95% intervals and counts. The last three columns count correct answers by whether the target used two differences (120), one of each (180) or two sums (60). The JSONL files record generated worlds, prompts, model outputs, usage and links from subquestions to final calls. Join prompt and response rows by id. audit.txt contains consistency checks and additional diagnostics.

Run offline in this folder using Python 3.13 with NumPy and Matplotlib (tested with 2.5.3 and 3.11.2 respectively).

    python3 analyze.py
    python3 plot.py

To collect new responses, copy only the Python files to an empty directory, set FIREWORKS_API_KEY in the environment and run the following in order. This uses the paid API. Existing response files are treated as a cache.

    python3 study.py make
    python3 study.py run
    python3 study.py pipeline
    python3 steps.py
    python3 context.py
    python3 matched.py
    python3 analyze.py
    python3 plot.py
