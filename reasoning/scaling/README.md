# Propagation depth and world size

Exploratory Fireworks experiment with accounts/fireworks/models/deepseek-v4p1-flash-1214. The original sweep contains 2,200 calls. Two subsequent exploratory checks add 140 calls. They reuse the same timelines and must not be treated as independent replications. No requests are needed for analysis.

## Design

Each world is a strict total order of N random three-digit event names. The model sees the N-1 adjacent comparisons in shuffled order and answers a binary question. A query spanning L links has depth ceil(log2 L) under parallel binary transitivity with adjacent comparisons given at depth zero. This counts deriving the order in the true direction. Reading off the binary answer is free even if the question reverses that order. A sequential traversal would instead visit L links. This design cannot isolate those two complexity measures.

The 24 seeded world families have nested central windows of 32, 64, 128, 256 and 512 events. Both query endpoints are interior to the smallest eligible window. Shared comparisons keep their relative presentation order. The same queries recur at larger sizes. Short intervals therefore tend to lie near the center of the large timelines. Input length covaries with N. Gaps are 1, 2, 3, 4, 5, 8, 12, 24, 48, 96, 192 and 384, up to 75% of N. Only 512 reaches depth 9. There are 50 size-by-gap cells.

Temperature is zero. Each cell has 24 direct calls with reasoning effort none and 20 high-effort calls on the first 20 families, equally split between Y and N. Completion limits are 6 and 8,192 tokens respectively. The reasoning column uses reported reasoning tokens, total is completion tokens, input is prompt tokens, and finish records the API stop reason. Empty capped answers count as errors. Capped lengths remain in the summaries as observed. Their uncapped lengths are unknown.

## Findings

Direct accuracy is 115/120, 95/120, 134/240 and 326/720 at depths 0, 1, 2 and 3 or higher. Reasoning accuracy is 996/1,000, including two cap hits and two completed errors. At depths 4 through 9 it is 400/400. Near-ceiling and near-chance performance limit comparisons. See Scaling.pdf for pooled curves and Direction.pdf for the split by correct answer. Saturation.pdf gives individual observations at depth 5 and event coverage in the original sweep.

For direct accuracy, analyze.py evaluates empirical bin means. Each fold tests a world size and a block of four families. Training excludes both that size and that whole block. Only test rows with training support for all predictors count. On the 1,032 supported derived queries, Brier scores are 0.2411 for depth, 0.2417 for exact gap, 0.2631 for depth minus log2 N and 0.2513 for a constant. Lower is better. Depth and gap share most of their information. Only depths 2 and 3 have multiple tested gaps. The largest gap has no out-of-size support. No significance or unique scaling law is claimed.

## Follow-ups

The reversal check adds 100 calls at L=24 by swapping the two names in each question on the first 20 families. Each pair has identical context, input length and depth. The correct answer changes together with direction. All 60 pairs for N of 128 or more used more reasoning tokens in the N-answer direction. At 512 the paired medians are 320 and 2,285.5 and all 40 answers are correct. There is one completed error at 32 and one cap at 256 across the 200 paired observations. The table in Direction.pdf combines original and reversal trials. Its curves use the original sweep alone.

Position.pdf tests a possible explanation. Each of the 20 N-answer questions at 512 is held fixed. Rotating the timeline replaces just one line of facts, keeping the queried interval intact. The first named event is 12 or 475 links from the end instead of 241–246. Median tokens are 1,162.5, 2,285.5 and 3,737 from near end to near start. Only 12/20 pairs increase between extremes and 9/20 increase at both steps. Two far-from-end calls hit the cap. Large variation near the end cautions against assuming a single search algorithm.

Span is the longest contiguous run in links of written event IDs in either true direction after collapsing immediate repeats. Covers and full flag whether any run contains both endpoints or the entire timeline. Mentions counts recognized ID mentions. These summary fields are available for high-effort sweep families 13–20 and the added calls. Empty values mean unmeasured. The matched span comparison in paired.py uses only families 13–20. At 512 and gap 24 the eight Y runs span 24–25 links and the eight N runs span 241–244. Written runs can omit steps, repeat facts or follow a solution. They are a behavioral proxy. The archive retains aggregate counts only.

## Files and reproduction

Scaling-trials.csv has all 2,340 rows. Stage distinguishes sweep, reversal and position. World is the one-based family index. Tail identifies the two rotated conditions. Scaling-by-depth.csv, Scaling-by-gap.csv and Scaling-direction.csv describe the original sweep. Scaling-paired.csv and Scaling-position.csv summarize the controls. Prompts are in prompts.jsonl, flip-prompts.jsonl and position-prompts.jsonl. Join by world, n and gap within stage, adding tail for position. The six remaining JSONL files contain recorded outcomes.

Run in this directory with Python 3.10 or later. Run outcome.py last to produce the complete CSV after the intermediate exports. The plot scripts use ReportLab and the macOS Arial paths in figure.py. Adjust those paths on other systems.

    python3 verify.py
    python3 analyze.py
    python3 paired.py
    python3 outcome.py
    python3 figure.py
    python3 dist.py
    python3 direction.py
    python3 plot_position.py

For a fresh paid run, copy only the Python files to an empty directory, set FIREWORKS_API_KEY in the environment, execute the following and then run the analysis commands above. Results may vary. The runner resumes existing files.

    python3 run.py high 12 22
    python3 run.py none 24 9
    python3 extra.py
    python3 flip.py
    python3 position.py 12
    python3 position.py 475
