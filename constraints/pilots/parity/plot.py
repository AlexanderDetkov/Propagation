"""Show the two matched constraints by proof depth and semantic setting."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
with (root / "accuracy.csv").open() as f:
    values = {(r["constraint"], r["setting"], int(r["value"])): float(r["accuracy"]) * 100
              for r in csv.DictReader(f) if r["group_by"] == "depth"}

fig, (a, b) = plt.subplots(1, 2, figsize=(10.8, 4.9))
fig.subplots_adjust(left=.07, right=.975, bottom=.23, top=.74, wspace=.39)
fig.text(.027, .91, "Strict order and parity across five settings", size=17, weight="bold")
fig.text(.028, .85, "DeepSeek V4.1 Flash    /    50 matched worlds    /    5,000 direct answers", color="#45586a")
names = ["School", "Company", "Sports", "Travel", "Conference"]
for ax, label in [(a, "Accuracy by binary proof depth"), (b, "Two facts, one inference")]:
    ax.set_title(label, loc="left", size=12, weight="bold", pad=10)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6)
    for spine in ax.spines.values():
        spine.set_visible(False)
for i, name in enumerate(names):
    b.plot([values[key,name,1] for key in ("Strict order","Parity")],[i,i],color="#bfced7",lw=2)
for key, color, marker in [("Strict order","#00776d","o"),("Parity","#c75522","s")]:
    a.plot(range(4), [values[key,"All",d] for d in range(4)], label=key, color=color, marker=marker,
           ms=8, lw=2, markeredgecolor="white")
    b.scatter([values[key,name,1] for name in names], range(5),color=color,marker=marker,s=65,ec="white",zorder=3)
a.set(xticks=range(4), ylim=(40,102), ylabel="Correct answers (%)")
a.set_xticklabels(["0\n1 fact","1\n2 facts","2\n3 facts","3\n5 or 7 facts"])
a.axhline(50,ls="--",color="#88949f",lw=1.2)
a.grid(axis="y", color="#e9edf1")
b.set(yticks=range(5), yticklabels=names, ylim=(4.5,-.5), xlabel="Correct answers (%)")
b.grid(axis="x",color="#e9edf1")
fig.legend(*a.get_legend_handles_labels(), loc="upper right", bbox_to_anchor=(.985,.94),frameon=False,ncol=2)
fig.text(.03,.047,"Chance is 50%. Both tasks use the same people, query endpoints and sentence order.",color="#45586a")
for ext in ("pdf","png"):
    fig.savefig(root / f"Order-parity.{ext}", dpi=175)
