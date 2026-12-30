# Temporal propagation in language models

The four-page note defines the study. This kit contains generated stimuli, an independent constraint solver, training and evaluation splits, and an offline scorer. It contains no model results. The scripts use only the Python standard library. Run them from this directory with Python 3.9 or newer. No network access, provider calls or training jobs are built in.

## Start with the 950-question pilot

Use pilot.jsonl. It contains the 38 historical recall questions and 38 anchors × 2 sources × 4 lengths × 3 edits. The lengths 2, 4, 8 and 9 give binary depths 1, 2, 3 and 4. The questions are already shuffled. They are a subset of the full study and their answers can be reused.

Send **only the prompt field**, once per fresh conversation. Identifiers encode conditions and must stay outside the prompt. Use one fixed model snapshot, direct answers, reasoning disabled where supported, no retrieval or tools, and fixed decoding parameters. Record model, date, parameters, token counts and unmodified answer. Save one JSON object per line, for example

    {"id":"recall-00","answer":"1809"}

The example illustrates formatting. Save a null answer for a failed call after a predeclared retry policy. Unexpected output counts as an error. The scorer strips whitespace and accepts either case for Y or N. Years require four digits. Never include the correct answer, condition or another trial in chat history.

    python3 score.py responses.jsonl pilot > pilot-results.csv

Plot all_exact (the primary endpoint) against binary depth, with separate curves for shown_anchor and memory_anchor. Plot selective_shift beside it. Inspect the within-anchor difference shown_minus_memory, first on all anchors and then on those recalled correctly. The latter is a descriptive subset selected by a separate question. Repeat the recall check or vary wording for a stronger replication. One successful response is weak evidence of robust knowledge.

A useful third measure is all_relative_to_recall. For the memory condition, subtract the independently recalled year from each predicted year. Check that all three differences equal their true cumulative offsets. A constant anchor error passes this test and fails all_exact. An answer that tracks the edited link while ignoring other links can pass selective_shift and fail both tests.

## Full direct evaluation

Use prompts.jsonl in randomized order for each model. items.jsonl is the complete answer key. It has 4,650 records in four stages.

| Stage | Trials | Design |
|---|---:|---|
| core | 2,304 | 32 families × 6 lengths × 3 constraints × 4 edit combinations |
| recall | 38 | A birth or death year in isolation |
| history | 256 | 32 pairs × 2 directions × 4 choices of supplied dates |
| anchor | 2,052 | 38 anchors × 3 sources × 6 lengths × 3 edits |

    python3 score.py responses.jsonl items > direct-results.csv

Use --subset only for intentional subsets of complete groups. Missing arms cause an error. Include the recall records to obtain recall-stratified scores. Family numbers are local to a stage, except that recall and anchor share indices. Historical seeds come from the earlier DeepSeek-timelines.csv pilot. The checks establish consistency with the supplied years. They do not verify biographies or corpus exposure. Prior knowledge is observational.

### Binary tasks

Each family fixes the 20 names, two chains, display order and direction choices. The queried segment, values and position of the edited link can vary with length. The model sees 18 observations throughout. The numeric tasks use the same family threshold R from 44 to 65 and a margin of 1, 2 or 3 years. The endpoint separation for signed offsets, or the largest possible separation for bounds, moves from R minus the margin to R plus the margin. For order, one comparison reverses. The first bit of the arm selects a relevant edit. The second selects an edit on the disjoint chain.

The four labels in order 00, 10, 01, 11 are Y, N, Y, N. An N means the relation is not guaranteed. In the order and bound tasks the edited relation is possible but undetermined. In the exact task it is contradicted. The status field distinguishes these. The depth and support fields on negative items describe the matched entailed partner only. An undetermined relation has no finite positive proof.

Use paired_correct, the mean of success on 00 with 10 and on 01 with 11. Report all_four, both_unchanged and per-item accuracy too. Independent fair guesses give expected paired_correct of 0.25. A constant answer gets zero. The same prompt pair is never shown together.

Report L and d separately. Compare 3 versus 4, and 5 versus 8, within depth. Compare 4 versus 5, and 8 versus 9, across boundaries. A depth-only description predicts flat performance within a depth band. The support and proof-size variables differ by one everywhere. This pilot cannot separate their effects. The three tasks draw on the same interval algebra and differ in arithmetic and negative labels. A gap alone cannot identify a learned internal rule.

As a descriptive propagation length, report the largest consecutive sampled depth from 1 at which mean paired_correct stays at least 0.5. Average equally across tested lengths within a depth. Report below 1 if the first depth fails, and at least 4 if none fail. Always show the underlying curve. This threshold is a study convention. Compare thresholds 0.4 and 0.6 before interpreting a ranking.

### Year tasks

The three arms 00, 10, 01 are baseline, relevant edit and unrelated edit. The latter two use the same signed change. The displayed year counts as one premise. An omitted historical year counts as one assumed premise. For a given anchor the world stays fixed across depths. The first link changes while the queried event moves down the chain.

Score all_exact, selective_shift, baseline_exact, delta_correct and unchanged. The last two show which part of selective_shift failed. For history, first_date refers to the death and second_date to the birth regardless of question direction. Also report both_recalled subsets. Check small and large gaps separately with the gap field.

## Training follow-up

Each split m in 1, 2, 4, 8 needs a separate model run from the same base weights. Use independent seeds for replication and pair seeds across interventions. Never train on evaluation JSONL. Only train/ or sft/ contains training data. Select exactly one matching file per run.

- train/m1-00.txt and its counterparts contain one atomic fact per line for continued language modeling. Use separate examples to avoid accidentally concatenating a proof.
- sft/ has corresponding single-fact questions and integer answers for supervised fine-tuning. Use a loss on answers. Training templates differ across objectives, so interpret the comparison as one between complete protocols.
- The suffix 00 means the original corpus. The 10 and 01 alternatives change one old fact per family, on the relevant or irrelevant branch respectively. Keep order, optimizer, initialization and filler matched. Do not mix conditions. Use checkpoints after 0, 1, 4, 16 and 64 exposures per fact. Match total tokens with disjoint filler. Report both exposure and token counts.

### Changing old facts at fixed prompts

learned.jsonl has 384 rows. Each row specifies the corpus for the model answering that question. Use the same filename stem under sft/ for supervised training. Test prompt text is identical across three training variants for each family and m. Collect predictions across matched runs for one checkpoint, objective and seed before scoring.

    python3 score.py old-edits.jsonl learned > old-edits.csv

probes.jsonl separately checks atomic offsets and net offsets of learned tails. Orientation is tested both ways. At m=8 the tail is one link and these probes overlap. Deduplicate identical questions per model if desired and map responses back to all IDs. Never include these evaluations in training. Score each checkpoint independently.

    python3 score.py offsets.jsonl probes > offsets.csv

### Changing new facts at fixed weights

late.jsonl contains 384 rows. Use the original 00 training corpus for every arm. The edit acts on a test-time starting year. Run and score one prompt field at a time.

| Field | Model | Facts supplied |
|---|---|---|
| raw_prompt | Base | All observations. There are 96 distinct prompts replicated across splits. Reuse identical answers. |
| cached_prompt | Base | The two net offsets of the old tails plus new facts. |
| trained_prompt | Corresponding 00 checkpoint | Only the new facts. Also run the untrained model for a control. |

    python3 score.py new-edits.jsonl late > new-edits.csv

Keep responses to each prompt field in separate files. Depth after integration is an ideal reference. Prompt length, tail length and the amount of exposure also change with m. Repeat with matched irrelevant filler and evaluate fresh all-in-context worlds at every checkpoint. A successful old edit indicates that learned facts affect downstream answers. Whether the model precomputed a summary during training or formed it at test time remains open.

## Statistical units and replication

For pilot curves the scorer reports equal-weight family means and pointwise 95% percentile intervals from 2,000 family bootstrap resamples. Families are synthetic worlds or historical event anchors. The shown-minus-memory contrast is computed within anchor. Historical pairs reuse people, so simple pair-independent intervals are omitted. In training, families share a fitted model. The intervals are conditional on that model. Replicate with at least three seeds and use paired seed and family resampling for confirmatory training comparisons. Retain all arms and lengths together. Use fresh people or event sets before generalizing outside the pilot.

## Rebuild and verify

The fixed files are ready to use. To regenerate them, run these in order.

    python3 generate.py
    python3 verify.py
    python3 prepare.py
    python3 score.py test

The solver parses displayed constraints and computes both bounds by directed shortest paths. It checks consistency, relevant versus unrelated interventions, connectivity and essential links, the old and new split, and exact years. The historical checks compare with the supplied seed table. Automated scoring tests use oracle answers, invalid responses and artificial date shifts. No tests are model measurements. The editable note builds with XeLaTeX or Tectonic.
