# Order from memory: does the kind of fact matter? (DeepSeek V4.1 Flash, 2026-12-23)

"Who comes from whom", two options, no reasoning, nothing in the prompt. Wrong option is either *unrelated* (elsewhere in the same field) or *close* (same family of links, but not in the line). Main scores keep only chains where DeepSeek gets every single link right.

- `experiment.py`, `facts.py`, `scores.txt`: nine kinds of facts, links written by hand, mostly famous things. 19,508 questions.
- `fetch.py`, `wiki.py`, `wiki-scores.txt`: teachers and rivers from Wikidata, larger and less famous. 16,514 questions. `CONTACT=your@email python3 fetch.py teachers rivers`

At 3+ facts the Wikidata *close* option is often fewer links away than the right one, which makes it harder. Wikidata teacher lists are incomplete, so a few *close* options may secretly be right; rivers are safer.
