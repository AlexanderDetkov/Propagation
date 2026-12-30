"""Accuracy on the same timeline questions, by binary proof depth."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
METHODS = {
    "direct": ("Direct", "#257de0", "o"),
    "replay": ("Iterated timeline", "#f47230", "s"),
    "extracted": ("Timeline + positions", "#007e69", "D"),
    "high": ("High reasoning", "#703bb2", "^"),
}


def summarize():
    with (ROOT / "comparison" / "DeepSeek-reasoning.csv").open() as stream:
        trials = list(csv.DictReader(stream))
    assert len(trials) == len({t["trial"] for t in trials}) == 224
    rows = []
    for depth in range(7):
        group = [t for t in trials if int(t["depth"]) == depth]
        assert len(group) == len({t["world"] for t in group}) == 32
        distances = {int(t["distance"]) for t in group}
        assert len(distances) == 1
        length = distances.pop()
        assert (length - 1).bit_length() == depth
        for key, (label, _, _) in METHODS.items():
            correct = sum(int(t[key + "_correct"]) for t in group)
            rows.append(dict(method=label, k=length, binary_depth=depth,
                             answers=len(group), correct=correct, accuracy=100*correct/len(group)))
    return rows


def plot(rows):
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    fig.subplots_adjust(top=.75, left=.10, right=.97, bottom=.20)
    fig.text(.035, .92, "How far does reasoning extend strict order?", fontsize=17, weight="bold")
    fig.text(.035, .85, "DeepSeek V4.1 Flash   /   32 timelines   /   64 events each   /   224 paired questions", fontsize=10, color="#444")
    ax.axhline(50, color="#777", linewidth=1.3, linestyle="--")
    for label, color, marker in METHODS.values():
        subset = [r for r in rows if r["method"] == label]
        ax.plot([r["binary_depth"] for r in subset], [r["accuracy"] for r in subset],
                color=color, marker=marker, ms=8, markeredgecolor="white", lw=2, label=label)
    ax.set(ylim=(35,104), xlim=(-.16,6.16), xticks=range(7), ylabel="Correct answers (%)",
           xlabel="Binary proof depth")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e5e5e5")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0)
    ax.legend(loc="lower left", bbox_to_anchor=(-.08,1.005), ncol=4, frameon=False,
              fontsize=9.6, borderaxespad=0, columnspacing=1.4)
    fig.text(.035,.035,"Dashed line shows chance. Methods differ in the number of calls and the available tokens.",fontsize=10,color="#555")
    for ext in ("png","pdf"):
        fig.savefig(RESULTS / f"accuracy.{ext}", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    rows = summarize()
    with (RESULTS / "accuracy.csv").open("w", newline="") as out:
        data = csv.DictWriter(out, fieldnames=rows[0])
        data.writeheader()
        data.writerows(rows)
    plot(rows)
