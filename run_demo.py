"""Generate -> score -> fix -> score again, and write a small report."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from data.generate_synthetic import generate
from mdg.fix import clean
from mdg.rules import run_all
from mdg.score import DIMENSIONS, score

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"


def main():
    REPORTS.mkdir(exist_ok=True)
    items, suppliers = generate()
    items.to_csv(ROOT / "data" / "items.csv", index=False)
    suppliers.to_csv(ROOT / "data" / "suppliers.csv", index=False)

    issues_before = run_all(items, suppliers)
    before = score(items, issues_before)

    cleaned, changes = clean(items)
    issues_after = run_all(cleaned, suppliers)
    after = score(cleaned, issues_after)

    issues_before.to_csv(REPORTS / "issues.csv", index=False)
    issues_after.to_csv(REPORTS / "issues_after.csv", index=False)
    changes.to_csv(REPORTS / "change_log.csv", index=False)
    cleaned.to_csv(REPORTS / "items_clean.csv", index=False)

    table = pd.DataFrame({"before": before, "after": after})
    print(f"Items: {len(items)} -> {len(cleaned)} after merging duplicates")
    print(f"Issues: {len(issues_before)} -> {len(issues_after)}   Changes logged: {len(changes)}")
    print(table.to_string())

    labels = [d.replace("_", "\n") for d in DIMENSIONS] + ["overall"]
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar([i - 0.2 for i in x], table["before"], width=0.4, label="before", color="#cbd5e1")
    ax.bar([i + 0.2 for i in x], table["after"], width=0.4, label="after", color="#2563eb")
    for i, (b, a) in enumerate(zip(table["before"], table["after"])):
        ax.text(i - 0.2, b + 1, f"{b:.0f}", ha="center", fontsize=8)
        ax.text(i + 0.2, a + 1, f"{a:.0f}", ha="center", fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 110)
    ax.set_ylabel("quality score (0-100)")
    ax.set_title("Item master quality, before and after governed fixes (synthetic data)")
    ax.legend(loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(REPORTS / "quality_before_after.png", dpi=150)
    plt.rcParams["svg.hashsalt"] = "hfmg"
    fig.savefig(REPORTS / "quality_before_after.svg", metadata={"Date": None})
    return table


if __name__ == "__main__":
    main()
