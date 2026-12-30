# Equivalence through copied values

Each synthetic world contains four disjoint chains with six distinct letters per chain. One letter at each root is assigned a digit. Successive equalities copy that value, for example A = 3, B = A, C = B. The question asks for exactly one digit. There are 24 shuffled or interleaved lines per prompt. The source values are a permutation of 1 to 4. Every cell has 20 correct answers of each digit, for a total of 80 worlds. Each fact is a separate equality. The generator does not tell the model that the four source digits are distinct.

The background rule permits assigning a named letter its digit when the immediately preceding letter's value and their equality are available. For L links, allowing only individual letter values as new facts, support is L+1 and size and depth are both L under two-premise entailment. Proof measures are relative to this vocabulary. If arbitrary intermediate equalities between letters were permitted, transitivity could combine subchains in parallel. Under either convention, changing the presentation order preserves the logical problem. This design cannot distinguish support from depth or proof size as distance increases. It can test whether they are sufficient.

## Design

6,480 scored answers via Fireworks. Models are DeepSeek V4.1 Flash 1214, Qwen4 Max and Kimi K3. Each call was independent, with temperature zero, no demonstrations, reasoning effort none and a grammar permitting one digit. Every recorded call stopped normally with zero reported reasoning tokens. The API reported 151, 158 and 168 input tokens respectively, always constant within a model. One delayed DeepSeek response was retried. Only one result was used for that world, order and distance.

Main sweep (4,320). Each of 80 worlds was queried at distances 0 to 5 under three orders on each model. Zero is explicit recall. Each chain was assigned six random line positions, interleaved with the other chains. The chain's positions stay fixed across conditions. Forward puts the assigned digit first and each copy after its source. Reverse inverts that order. Shuffled uses the original random permutation. The same 24 facts and the same question were used in each matched comparison.

Follow-ups (2,160). The starting point for every intervention is the forward prompt. At distances 3 to 5, interior reverses the intermediate lines in the queried segment while preserving both ends. At distance 5, endpoints swaps only the root and last line. Path_reverse reverses just the queried chain. Other_reverse and other_random reverse or shuffle just the other three chains. Fixed_digits_reverse and fixed_digits_random change only the five copy lines of each unrelated chain in its own slots. All four digit assignments and every line on the queried chain stay in exactly the same positions. Reordering can affect retrieval, recency, distractor salience or other prompt cues. These data do not establish a particular internal mechanism.

## Findings

Mean accuracies on five links were 73.3% forward, 50.0% shuffled and 50.4% reverse. With the three unrelated chains forward, reversing only the queried chain gave 75.8%. With the queried chain forward, shuffling the three unrelated chains gave 42.1%. Keeping all four digits in place and shuffling only unrelated copy lines gave 44.6%. This last intervention dropped accuracy by 28.75 percentage points relative to forward (paired world bootstrap, 20,000 resamples, 95% interval approximately 22.5 to 35.4 points). The three models are kept together when resampling, so the interval describes variation across these synthetic worlds, conditional on the chosen models. The effect varies across models. In particular, the Qwen interval for this contrast includes zero.

Copy-scores.csv compares categorical predictors of correct-answer probability via Brier score. Lower is better. The main sweep is split into 10 held-out sets of eight worlds, with the full world excluded across all distances and presentations. Recall is excluded. Backward links counts adjacent facts on the proof path encountered in the opposite order to copying. Follow-up conditions are outside this fit. Copy-summary.csv gives the count correct out of 80 in each model column, plus aggregate results out of 240. Copy-trials.csv includes each prompt, answer and zero-based path positions in source-to-target order.

## Reproduce

The JSONL files store the scored calls. Run python3 analyze.py for offline validation and analysis with NumPy. Run python3 plot.py for the PDF with ReportLab and macOS Arial fonts. To make a fresh paid run, copy only the Python files to an empty directory, set FIREWORKS_API_KEY in the environment, and run the commands below with each MODEL replaced by DeepSeek, Qwen and Kimi. The runner resumes existing logs.

    python3 run.py MODEL 80 14
    python3 control.py MODEL
    python3 endpoints.py MODEL
    python3 distractors.py MODEL
    python3 anchors.py MODEL
