# Does each written conclusion follow from earlier premises?

Fireworks DeepSeek V4.1 Flash 1214, high reasoning, temperature zero, cap 4,096 generated tokens. Each comparison set is a shuffled list of all adjacent facts in a total order of 64 events. Observations are available at time zero. Every question and every API call is independent of previous conversations. The same 32 worlds recur at each depth.

## Written proof test

Proof-certificates.csv contains the full task prompts and mathematical certificates for 64 paired tasks at binary depths 3 and 4. Both ask for a proof in comparisons. The rule condition additionally requires one transitive inference per line and the target last. Run python3 recheck.py for an independent offline check of every certificate.

Strict validity requires every new line a < b to have a witness m with a < m and m < b either given or previously verified, and the last line to be the true target. Tree depth is the minimum dependency depth of the target using valid earlier lines in that particular certificate. The benchmark depth uses all possible proofs. A serial proof can have depth 15 on a depth-4 problem. Late counts lines lacking any earlier witness for which a witness appears later. Omitted counts lines for which no witness occurs anywhere. Cascade counts local steps that rely on unchecked earlier lines. Only final jump means precisely the last line lacks a local witness among earlier stated facts. Max local depth measures the largest ceiling log2 of shortest path length from earlier stated comparisons for a line, allowing earlier shortcuts. All statements in these outputs were true.

## Descriptive test of unconstrained behavior

Trace-statistics.csv gives event-mention statistics only for a separate rerun of the original 224 answer-only prompts. The API returned 222 correct answers and 2 timeouts at the token limit. These are new runs. Final answers alone do not reveal the time at which a model first knows the answer.

Path means a run of consecutive event mentions traverses the entire queried interval in either direction without gaps. Chain collapses consecutive duplicates first, so separate links that repeat their shared endpoint count. Full and full2 extend this test to all 64 events. Links_all means every necessary adjacent pair occurs next to each other somewhere in the mention stream in either order. This may reflect copying alone. Binary, binary2 and binary4 are heuristic checks for an explicit derivation using comparison endpoints one, up to two or up to four event mentions apart. They grant the true direction and require a verified witness before admitting each comparison, then test support for the final answer. A list can encode a comparison implicitly without writing each binary inference. None of these text statistics identifies private computational states.

The two test formats differ and neither establishes that writing an intermediate fact causes a particular prediction. A follow-up could intervene on intermediate facts while controlling for the effect of inconsistent context.
