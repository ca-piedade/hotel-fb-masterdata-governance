"""Data-quality rules for the item master.

Each rule returns a DataFrame with the columns item_id, dimension, rule, reason.
"""
import re
from datetime import date
from difflib import SequenceMatcher

import pandas as pd

VALID_UNITS = {"kg", "L", "unit"}
STANDARD_CATEGORIES = {"Produce", "Dairy", "Meat", "Fish", "Dry goods", "Beverages"}
REQUIRED = ["name", "category", "base_unit", "supplier_id", "allergens", "cost"]
STALE_DAYS = 365
SIMILARITY = 0.9


def _issues(df, mask, dimension, rule, reason):
    out = df.loc[mask, ["item_id"]].copy()
    out["dimension"] = dimension
    out["rule"] = rule
    out["reason"] = reason if isinstance(reason, str) else reason[mask].values
    return out


def _blank(s):
    return s.isna() | (s.astype(str).str.strip() == "")


def completeness(items):
    parts = [_issues(items, _blank(items[c]), "completeness", f"missing_{c}", f"{c} is empty") for c in REQUIRED]
    return pd.concat(parts, ignore_index=True)


def validity(items):
    bad_unit = ~items["base_unit"].isin(VALID_UNITS)
    bad_conv = pd.to_numeric(items["conversion_factor"], errors="coerce").fillna(0) <= 0
    return pd.concat([
        _issues(items, bad_unit, "validity", "non_standard_unit",
                "base unit '" + items["base_unit"].astype(str) + "' is not kg, L or unit"),
        _issues(items, bad_conv, "validity", "invalid_conversion", "conversion factor is zero or negative"),
    ], ignore_index=True)


def consistency(items):
    bad_cat = ~items["category"].isin(STANDARD_CATEGORIES)
    # the same normalised name should not have wildly different conversion factors
    key = items["name"].map(normalise_name)
    med = items.groupby(key)["conversion_factor"].transform("median")
    off = (items["conversion_factor"] > 0) & ((items["conversion_factor"] / med).sub(1).abs() > 0.5) & items["base_unit"].isin(VALID_UNITS)
    return pd.concat([
        _issues(items, bad_cat, "consistency", "non_standard_category",
                "category '" + items["category"].astype(str) + "' is not in the standard list"),
        _issues(items, off, "consistency", "conversion_outlier", "conversion factor differs from the same item elsewhere"),
    ], ignore_index=True)


def normalise_name(name: str) -> str:
    n = re.sub(r"(\d),(\d)", r"\1.\2", str(name).lower())
    n = re.sub(r"(\d)\s+(kg|g|l|ml)\b", r"\1\2", n)
    n = re.sub(r"[^a-z0-9. ]|\.(?!\d)", " ", n)
    words = []
    for w in n.split():
        if w.endswith("oes") and len(w) > 4:
            w = w[:-2]
        elif w.endswith("s") and not w.endswith("ss") and len(w) > 3:
            w = w[:-1]
        words.append(w)
    return " ".join(words)


def find_duplicate_groups(items, threshold=SIMILARITY):
    """Group items at the same property whose normalised names are near-identical."""
    group = {}
    for prop, sub in items.groupby("property"):
        reps = []  # (normalised name, group id)
        for idx, name in zip(sub.index, sub["name"]):
            n = normalise_name(name)
            for rn, gid in reps:
                if SequenceMatcher(None, n, rn).ratio() >= threshold:
                    group[idx] = gid
                    break
            else:
                gid = f"{prop}|{n}"
                reps.append((n, gid))
                group[idx] = gid
    return pd.Series(group).reindex(items.index)


def uniqueness(items):
    groups = find_duplicate_groups(items)
    dup = groups.duplicated(keep="first")
    return _issues(items, dup, "uniqueness", "near_duplicate",
                   "looks like a duplicate of another item at the same property")


def referential_integrity(items, suppliers):
    known = set(suppliers["supplier_id"])
    orphan = ~_blank(items["supplier_id"]) & ~items["supplier_id"].isin(known)
    return _issues(items, orphan, "referential_integrity", "orphan_supplier",
                   "supplier '" + items["supplier_id"].astype(str) + "' is not in the supplier table")


def timeliness(items, today=date(2026, 12, 1), max_age_days=STALE_DAYS):
    age = (pd.Timestamp(today) - pd.to_datetime(items["last_updated"])).dt.days
    return _issues(items, age > max_age_days, "timeliness", "stale_record",
                   "not reviewed for more than " + str(max_age_days) + " days")


def run_all(items, suppliers):
    return pd.concat([
        completeness(items), validity(items), consistency(items),
        uniqueness(items), referential_integrity(items, suppliers), timeliness(items),
    ], ignore_index=True)
