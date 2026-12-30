"""Build a short pilot and training diagnostics from verified items. Offline only."""
from collections import defaultdict
from generate import dump, roll, root
from verify import read, parse, bounds


def offset_question(start, end):
    return (
        f"What is the year of {end} minus the year of {start}? "
        "Reply with just the integer, using a minus sign for a negative value."
    )


def prepare():
    pilot = [
        dict(id=x["id"], prompt=x["prompt"])
        for x in read("items.jsonl")
        if x["stage"] == "recall" or (
            x["stage"] == "anchor"
            and x["task"] in ("memory_anchor", "shown_anchor")
            and x["L"] in (2, 4, 8, 9)
        )
    ]
    roll("pilot").shuffle(pilot)
    assert len(pilot) == 950 and len({x["id"] for x in pilot}) == 950
    dump(pilot, "pilot.jsonl")

    # Single-fact training examples. No net offsets or probe answers enter training.
    corpora = {}
    sft = root / "sft"
    sft.mkdir(exist_ok=True)
    for path in sorted((root / "train").glob("m*-*.txt")):
        examples = []
        by_world = defaultdict(list)
        for sentence in path.read_text().splitlines():
            fact = parse(sentence)
            start, end, low, high = fact
            assert low == high
            by_world[int(start[1:4])].append(fact)
            examples.append(dict(prompt=offset_question(start, end), answer=str(low)))
        corpora["train/" + path.name] = by_world
        dump(examples, "sft/" + path.stem + ".jsonl")

    probes = []
    base = {(r["family"], r["m"]): r for r in read("late.jsonl") if r["arm"] == "00"}
    for row in read("learned.jsonl"):
        f, m, corpus = row["family"], row["m"], row["corpus"]
        facts = corpora[corpus][f]
        # Use the endpoints from the unedited world, recomputing the value in each world.
        start, end, _, _ = parse(base[f, m]["summary"][0])
        lo, hi = bounds(facts, start, end)
        assert lo == hi and len(facts) == 2 * (9 - m)
        for j, (u, v, a, b) in enumerate(facts + [(start, end, lo, hi)]):
            if bounds(facts, start, u)[0] == float("-inf"):
                continue  # Only recall probes on the query path.
            assert a == b
            task = "net" if j == len(facts) else "atomic"
            # Reverse single-fact orientation at test time to avoid verbatim SFT matches.
            # Also include same-orientation probes to distinguish recall from reversal.
            for label, x, y, value in [(task, u, v, a), (task+"_reverse", v, u, -a)]:
                probes.append(dict(
                    id=f"{row['id']}-{label}-{j}", stage="probe", task=label, family=f,
                    corpus=corpus, arm=row["arm"], m=m, gold=str(value),
                    prompt=offset_question(x, y)
                ))
    assert len(probes) == 32 * 3 * 2 * (9 + 8 + 6 + 2)
    dump(probes, "probes.jsonl")
    print(f"PASS {len(pilot)} pilot prompts, {len(probes)} training diagnostics, "
          f"{len(corpora)} matched SFT corpora.")


if __name__ == "__main__":
    prepare()
