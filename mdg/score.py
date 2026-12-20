"""Quality scores per dimension (0-100): share of items with no issue in that dimension."""
import pandas as pd

DIMENSIONS = ["completeness", "validity", "consistency", "uniqueness", "referential_integrity", "timeliness"]


def score(items, issues):
    n = len(items)
    out = {}
    for d in DIMENSIONS:
        bad = issues.loc[issues["dimension"] == d, "item_id"].nunique()
        out[d] = round(100 * (1 - bad / n), 1) if n else 100.0
    out["overall"] = round(sum(out[d] for d in DIMENSIONS) / len(DIMENSIONS), 1)
    return pd.Series(out)
