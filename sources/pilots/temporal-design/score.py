"""Score one model and checkpoint. Format in README.md. Python standard library."""
import argparse
import csv
import random
import re
import statistics
import sys
from collections import defaultdict

from verify import read
from generate import seeds


def parse_answer(value, stage):
    text = str(value).strip().upper()
    if stage in ("core", "history"):
        return text if text in ("Y", "N") else None
    pattern = r"[+-]?[0-9]+" if stage == "probe" else r"[0-9]{4}"
    return int(text) if re.fullmatch(pattern, text) else None


def aligned(a, b, c, delta):
    track = a is not None and b is not None and b - a == delta
    stable = a is not None and c is not None and c == a
    return dict(delta_correct=track, unchanged=stable, selective_shift=track and stable)


def score(data, pred):
    if not pred or not set(pred) <= {r["id"] for r in data}:
        raise ValueError("Empty predictions or unrecognized question ID")
    groups, metrics, recall, pairs = defaultdict(dict), defaultdict(list), {}, seeds()
    recalled_names, source_pairs = set(), defaultdict(dict)
    recalled_year = {}

    def put(stage, name, length, family, **results):
        for metric, result in results.items():
            metrics[stage, name, length, metric].append((family, float(result)))

    for row in data:
        if row["stage"] != "recall" or row["id"] not in pred:
            continue
        recalled_year[row["family"]] = parse_answer(pred[row["id"]], "recall")
        ok = recalled_year[row["family"]] == int(row["gold"])
        recall[row["family"]] = ok
        if ok:
            recalled_names.add((row["name"], row["kind"]))

    for row in data:
        if row["id"] not in pred:
            continue
        stage, family = row["stage"], row["family"]
        ans = parse_answer(pred[row["id"]], stage)
        gold = parse_answer(row["gold"], stage)
        task, length = row.get("task", "year"), row.get("L", row.get("m", 0))
        if stage == "probe":
            task += "_" + row["arm"]
        put(stage, task, length, family, accuracy=ans == gold, invalid=ans is None)
        if stage == "history":
            pair = pairs[family]
            if {(pair["first"], "death"), (pair["second"], "birth")} <= recalled_names:
                put(stage, task + "_both_recalled", length, family, accuracy=ans == gold)
        if stage in ("core", "anchor", "late", "learned"):
            groups[row["group"]][row["arm"]] = (row, ans)

    for key, block in groups.items():
        r = next(iter(block.values()))[0]
        stage, family = r["stage"], r["family"]
        length, task = r.get("L", r.get("m")), r.get("task", "year")
        arms = ("00", "10", "01", "11") if stage == "core" else ("00", "10", "01")
        if set(block) != set(arms):
            raise ValueError("Incomplete group " + key + ". Use null for invalid responses.")
        if stage == "core":
            a, b, c, d = (block[k][1] for k in arms)
            put(stage, task, length, family,
                paired_correct=((a == "Y" and b == "N") + (c == "Y" and d == "N")) / 2,
                both_unchanged=a is not None and b is not None and a == c and b == d,
                all_four=(a, b, c, d) == ("Y", "N", "Y", "N"))
            continue
        a, b, c = (block[k][1] for k in arms)
        result = aligned(a, b, c, r["delta"])
        result["baseline_exact"] = (a == int(block["00"][0]["gold"]))
        result["all_exact"] = all(ans == int(item["gold"]) for item, ans in block.values())
        put(stage, task, length, family, **result)
        if stage == "anchor":
            if task == "memory_anchor" and family in recalled_year:
                anchor = recalled_year[family]
                consistent = anchor is not None and all(
                    guess is not None and guess - anchor == int(item["gold"]) - item["year"]
                    for item, guess in block.values()
                )
                put(stage, task, length, family, all_relative_to_recall=consistent)
            source_pairs[family, length][task] = result
            if recall.get(family):
                put(stage, task + "_recall_correct", length, family, **result)

    for (family, length), sources in source_pairs.items():
        if {"shown_anchor", "memory_anchor"} <= set(sources):
            shown, memory = sources["shown_anchor"], sources["memory_anchor"]
            diff = {k: int(shown[k]) - int(memory[k]) for k in shown}
            put("contrast", "shown_minus_memory", length, family, **diff)
            if recall.get(family):
                put("contrast", "shown_minus_memory_recall_correct", length, family, **diff)
    return metrics


def report(metrics):
    writer = csv.writer(sys.stdout)
    writer.writerow(["stage", "setting", "support_or_late_m", "metric", "families",
                     "estimate", "lo", "hi"])
    for key, items in sorted(metrics.items()):
        groups = defaultdict(list)
        for family, value in items:
            groups[family].append(value)
        x = [statistics.mean(v) for f, v in sorted(groups.items())]
        n, rng = len(x), random.Random(21)
        lo = hi = ""
        # Pairs share people. Avoid confidence intervals treating pairs as independent.
        if key[0] != "history" and n > 1:
            ci = sorted(sum(rng.choices(x, k=n)) / n for _ in range(2000))
            lo, hi = round(ci[49], 5), round(ci[1949], 5)
        writer.writerow([*key, n, round(statistics.mean(x), 5), lo, hi])


def dataset(stage):
    if stage == "pilot":
        ids = {row["id"] for row in read("pilot.jsonl")}
        return [r for r in read("items.jsonl") if r["id"] in ids]
    return read(stage + ".jsonl")


def test():
    for stage in ("items", "pilot", "late", "learned", "probes"):
        data = dataset(stage)
        assert len(data) == len({r["id"] for r in data})
        metrics = score(data, {r["id"]: r["gold"] for r in data})
        for key, results in metrics.items():
            target = int(key[-1] != "invalid" and key[0] != "contrast")
            assert all(value == target for _, value in results), key
        if stage == "pilot":
            assert len(data) == 950
            assert len(metrics["contrast", "shown_minus_memory", 9, "all_exact"]) == 38
            shifted = {r["id"]: str(int(r["gold"]) + 1) for r in data}
            test_shift = score(data, shifted)
            assert all(v for f, v in test_shift["anchor", "memory_anchor", 9, "all_relative_to_recall"])
            assert not any(v for f, v in test_shift["anchor", "memory_anchor", 9, "all_exact"])
        bad = score(data, {r["id"]: None for r in data})
        assert all(v == (key[-1] == "invalid") for key, vals in bad.items() for _, v in vals)
    assert aligned(1800, 1804, 1800, 4)["selective_shift"]
    assert not aligned(1800, 1804, 1804, 4)["selective_shift"]
    assert not aligned(1800, 1800, 1800, 4)["selective_shift"]
    print("PASS all five oracle and invalid-response checks, paired contrasts and controls.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", help="JSONL file, or test for offline self-checks")
    parser.add_argument("stage", choices=("pilot", "items", "late", "learned", "probes"),
                        default="items", nargs="?")
    parser.add_argument("--subset", action="store_true", help="Allow complete groups only")
    args = parser.parse_args()
    if args.predictions == "test":
        test()
    else:
        rows = read(args.predictions)
        pred = {r["id"]: r["answer"] for r in rows}
        if len(pred) != len(rows):
            raise ValueError("Duplicate ID")
        data = dataset(args.stage)
        if len(data) != len(pred) and not args.subset:
            raise ValueError(f"Expected {len(data)} answers, got {len(pred)}. Use null for failures.")
        report(score(data, pred))
