"""Rebuild the three main comparisons offline from their saved responses."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(directory, script, *args, save=None):
    folder = ROOT / directory
    command = [sys.executable, "-B", script, *args]
    result = subprocess.run(command, cwd=folder, check=True, stdout=subprocess.PIPE)
    if save:
        (folder / "results" / save).write_bytes(result.stdout)


def main():
    for study in ("constraints", "sources"):
        print(f"Checking {study} and rebuilding figures…", flush=True)
        run(study, "audit.py")
        run(study, "experiment.py", "plot", save="scores.txt")
    run("constraints", "experiment.py", "average")
    print("Checking timelines and written proofs…", flush=True)
    run("reasoning/direct", "check.py")
    run("reasoning/comparison", "report.py")
    run("reasoning/proofs", "recheck.py")
    run("reasoning", "summarize.py")
    print("Done. See the results directory in each study.")


if __name__ == "__main__":
    main()
