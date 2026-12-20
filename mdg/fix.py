"""Simple governed fixes. Every change is written to a change log."""
import pandas as pd

from .rules import STANDARD_CATEGORIES, find_duplicate_groups

UNIT_MAP = {"g": ("kg", 1000), "ml": ("L", 1000)}
CATEGORY_MAP = {
    "produce": "Produce", "fruit & veg": "Produce",
    "dairy": "Dairy", "dairy & eggs": "Dairy",
    "meat": "Meat", "butchery": "Meat",
    "fish": "Fish", "seafood": "Fish",
    "dry goods": "Dry goods", "grocery": "Dry goods",
    "beverages": "Beverages", "drinks": "Beverages",
}


class ChangeLog:
    def __init__(self):
        self.rows = []

    def add(self, item_id, field, old, new, action):
        self.rows.append(dict(item_id=item_id, field=field, old=old, new=new, action=action))

    def frame(self):
        return pd.DataFrame(self.rows, columns=["item_id", "field", "old", "new", "action"])


def standardise_units(df, log):
    for i, row in df.iterrows():
        if row["base_unit"] in UNIT_MAP:
            unit, k = UNIT_MAP[row["base_unit"]]
            log.add(row["item_id"], "base_unit", row["base_unit"], unit, "standardise unit")
            df.at[i, "base_unit"] = unit
            df.at[i, "conversion_factor"] = row["conversion_factor"] / k
            df.at[i, "cost"] = round(row["cost"] * k, 2)
    return df


def standardise_categories(df, log):
    for i, row in df.iterrows():
        cat = row["category"]
        if cat not in STANDARD_CATEGORIES:
            new = CATEGORY_MAP.get(str(cat).strip().lower())
            if new:
                log.add(row["item_id"], "category", cat, new, "map category")
                df.at[i, "category"] = new
    return df


def merge_duplicates(df, log):
    """Keep one golden record per duplicate group.

    Survivorship: the most recently updated record wins; empty fields are filled
    from the other records in the group; the most common valid conversion factor is kept.
    """
    df = df.copy()
    df["_group"] = find_duplicate_groups(df)
    keep = []
    for _, g in df.groupby("_group", sort=False):
        g = g.sort_values("last_updated", ascending=False)
        golden = g.iloc[0].copy()
        for col in ["supplier_id", "allergens", "category"]:
            if str(golden[col]).strip() in ("", "nan"):
                filled = g[col][g[col].astype(str).str.strip().ne("") & g[col].notna()]
                if len(filled):
                    log.add(golden["item_id"], col, golden[col], filled.iloc[0], "fill from duplicate")
                    golden[col] = filled.iloc[0]
        valid = g.loc[g["conversion_factor"] > 0, "conversion_factor"]
        if len(valid):
            mode = valid.mode().iloc[0]
            if golden["conversion_factor"] != mode:
                log.add(golden["item_id"], "conversion_factor", golden["conversion_factor"], mode, "survivorship")
                golden["conversion_factor"] = mode
        for other in g["item_id"].iloc[1:]:
            log.add(other, "record", other, golden["item_id"], "merged into golden record")
        keep.append(golden)
    return pd.DataFrame(keep).drop(columns="_group").reset_index(drop=True)


def clean(items):
    log = ChangeLog()
    df = items.copy()
    df["supplier_id"] = df["supplier_id"].fillna("")
    df["allergens"] = df["allergens"].fillna("")
    df = standardise_units(df, log)
    df = standardise_categories(df, log)
    df = merge_duplicates(df, log)
    return df, log.frame()
