"""Generate a messy, fully synthetic item master for a fictional hotel group.

Everything here is made up: the hotel group, the properties, the suppliers and the items.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

SEED = 42
OUT = Path(__file__).resolve().parent
PROPERTIES = ["Seaside Lisbon", "Garden Porto", "Hill Sintra"]
TODAY = date(2026, 12, 1)

SUPPLIERS = [
    ("S001", "Atlantic Fresh Produce", "Produce"),
    ("S002", "Ribeira Dairy Co.", "Dairy"),
    ("S003", "Monte Meats", "Meat"),
    ("S004", "Costa Fish Market", "Fish"),
    ("S005", "Pantry Wholesale", "Dry goods"),
    ("S006", "Vinha Drinks", "Beverages"),
]

# name, category, base_unit, purchase_unit, conversion_factor, supplier, allergens, cost per base unit
CATALOGUE = [
    ("Tomato chopped 2.5kg", "Produce", "kg", "tin", 2.5, "S001", "", 1.80),
    ("Onion yellow", "Produce", "kg", "bag", 10, "S001", "", 0.90),
    ("Lettuce romaine", "Produce", "kg", "box", 5, "S001", "", 2.40),
    ("Lemon", "Produce", "kg", "box", 8, "S001", "", 1.60),
    ("Potato white", "Produce", "kg", "bag", 25, "S001", "", 0.55),
    ("Whole milk", "Dairy", "L", "pack", 6, "S002", "milk", 0.85),
    ("Butter unsalted", "Dairy", "kg", "box", 10, "S002", "milk", 7.90),
    ("Cream 35%", "Dairy", "L", "pack", 6, "S002", "milk", 3.20),
    ("Mozzarella block", "Dairy", "kg", "box", 4, "S002", "milk", 6.50),
    ("Eggs large", "Dairy", "unit", "tray", 30, "S002", "egg", 0.22),
    ("Chicken breast", "Meat", "kg", "box", 5, "S003", "", 6.80),
    ("Beef mince", "Meat", "kg", "box", 5, "S003", "", 8.40),
    ("Pork loin", "Meat", "kg", "box", 5, "S003", "", 6.10),
    ("Salmon fillet", "Fish", "kg", "box", 5, "S004", "fish", 14.50),
    ("Cod loin", "Fish", "kg", "box", 5, "S004", "fish", 12.90),
    ("Prawns peeled", "Fish", "kg", "box", 2, "S004", "crustaceans", 16.00),
    ("Flour wheat", "Dry goods", "kg", "bag", 25, "S005", "gluten", 0.60),
    ("Rice long grain", "Dry goods", "kg", "bag", 10, "S005", "", 1.20),
    ("Olive oil extra virgin", "Dry goods", "L", "can", 5, "S005", "", 6.90),
    ("Pasta penne", "Dry goods", "kg", "box", 6, "S005", "gluten", 1.40),
    ("Sugar white", "Dry goods", "kg", "bag", 10, "S005", "", 0.95),
    ("Peanut butter", "Dry goods", "kg", "jar", 1, "S005", "peanuts", 5.50),
    ("Orange juice", "Beverages", "L", "pack", 6, "S006", "", 1.70),
    ("Sparkling water", "Beverages", "L", "pack", 12, "S006", "", 0.45),
    ("Coffee beans", "Beverages", "kg", "bag", 1, "S006", "", 15.00),
]

CATEGORY_VARIANTS = {
    "Produce": ["produce", "Fruit & Veg", "PRODUCE"],
    "Dairy": ["dairy", "Dairy & Eggs"],
    "Meat": ["meat", "Butchery"],
    "Fish": ["fish", "Seafood"],
    "Dry goods": ["Dry Goods", "dry goods", "Grocery"],
    "Beverages": ["beverages", "Drinks"],
}


def messy_name(name: str, rng: random.Random) -> str:
    """Write the same item the way a different person might type it."""
    variants = [
        name.lower(),
        name.upper(),
        name.replace(".", ","),
        name.replace(" ", "  "),
        name + "s" if not name.endswith("s") else name,
    ]
    out = rng.choice(variants)
    if rng.random() < 0.4:
        out = out.replace("kg", " kg")
    return out


GRADES = ["", "Organic ", "Premium ", "Local "]


def generate(n_items: int = 300, seed: int = SEED, dup_share: float = 0.15):
    rng = random.Random(seed)
    combos = [(g, c, p) for c in CATALOGUE for p in PROPERTIES for g in GRADES]
    rng.shuffle(combos)
    n_dups = int(n_items * dup_share)
    base = combos[: n_items - n_dups]
    # some items get created twice at the same property, typed differently
    picks = base + [rng.choice(base) for _ in range(n_dups)]
    rows = []
    seen = set()
    for i, (grade, item, prop) in enumerate(picks):
        name, cat, base_u, purch, conv, sup, allergens, cost = item
        base = base_u
        name = grade + name
        is_dup = (grade, name, prop) in seen
        seen.add((grade, name, prop))
        row = dict(
            item_id=f"IT{i + 1:04d}",
            name=name,
            category=cat,
            base_unit=base,
            purchase_unit=purch,
            conversion_factor=float(conv),
            supplier_id=sup,
            allergens=allergens or "none",
            cost=round(cost * rng.uniform(0.9, 1.1), 2),
            property=prop,
            last_updated=(TODAY - timedelta(days=rng.randint(0, 300))).isoformat(),
        )
        r = rng.random
        if is_dup or r() < 0.15:
            row["name"] = messy_name(name, rng)  # near-duplicates and sloppy typing
        if r() < 0.10 and base in ("kg", "L"):  # unit mismatch: grams / millilitres
            row["base_unit"] = "g" if base == "kg" else "ml"
            row["conversion_factor"] = conv * 1000
            row["cost"] = round(row["cost"] / 1000, 5)
        if r() < 0.06:  # wrong conversion factor
            row["conversion_factor"] = rng.choice([0.0, -1.0, conv * 100])
        if r() < 0.08:
            row["supplier_id"] = ""
        if r() < 0.10:
            row["allergens"] = ""
        if r() < 0.05:
            row["supplier_id"] = rng.choice(["S099", "S120", "SUP-7"])  # orphan
        if r() < 0.20:
            row["category"] = rng.choice(CATEGORY_VARIANTS[cat])
        if r() < 0.12:
            row["last_updated"] = (TODAY - timedelta(days=rng.randint(400, 1200))).isoformat()
        rows.append(row)
    items = pd.DataFrame(rows)
    suppliers = pd.DataFrame(SUPPLIERS, columns=["supplier_id", "supplier_name", "segment"])
    return items, suppliers


def main():
    items, suppliers = generate()
    items.to_csv(OUT / "items.csv", index=False)
    suppliers.to_csv(OUT / "suppliers.csv", index=False)
    print(f"Wrote {len(items)} items and {len(suppliers)} suppliers to {OUT}")


if __name__ == "__main__":
    main()
