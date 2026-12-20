# Hotel F&B master-data governance: a small demo

A hands-on example of how governing the item master makes food & beverage data something you can trust. Fully synthetic data, plain Python.

## Why this matters

In a hotel kitchen, the item master is the list behind everything: what we buy, in which unit, from whom, at what cost, and with which allergens. When it is messy, the effects show up everywhere:

- **Cost**: the same tomatoes recorded in kg at one property and in grams at another make recipe costs and margins wrong.
- **Allergens**: an empty allergen field is not the same as "none", and it is the one mistake you really can't afford.
- **Waste**: duplicate items split stock across two records, so one runs out while the other goes off.
- **Reporting**: if three properties categorise the same item three ways, group reports don't add up.

Most of these problems don't come from the systems. They come from nobody owning the data.

## What the demo does

1. **Generates** a messy item master for a fictional hotel group with three fictional properties (300 items, 6 suppliers). It deliberately includes near-duplicate names, kg/g and L/ml mix-ups, wrong conversion factors, missing suppliers and allergens, supplier codes that don't exist, inconsistent categories, and records nobody has reviewed in over a year.
2. **Checks** it against six data-quality dimensions: completeness, validity, consistency, uniqueness (fuzzy name matching), referential integrity and timeliness. Every flagged row comes with a plain reason.
3. **Scores** each dimension from 0 to 100 (the share of items with no issue there), plus an overall score.
4. **Fixes** what can safely be fixed by rule: standard units, a fixed category list, and duplicates merged into one golden record. Every change goes into a change log.
5. **Scores again** and writes a short report.

## How to run it

```bash
pip install -r requirements.txt
python run_demo.py      # takes a few seconds
pytest -q
```

Outputs go to `reports/`. The CSVs there and in `data/` are generated on each run and are not kept in the repository: `issues.csv` (every issue found before fixing), `issues_after.csv`, `change_log.csv`, `items_clean.csv`, plus the chart below (`quality_before_after.svg` and `.png`).

## Results

From one run with the default seed:

| Dimension | Before | After |
|---|---|---|
| Completeness | 85.7 | 88.2 |
| Validity | 88.3 | 96.9 |
| Consistency | 75.7 | 98.4 |
| Uniqueness | 85.0 | 100.0 |
| Referential integrity | 94.7 | 94.5 |
| Timeliness | 89.3 | 91.4 |
| **Overall** | **86.5** | **94.9** |

300 items became 255 after merging duplicates. Issues went from 249 to 79, with 143 changes logged.

![Quality before and after](reports/quality_before_after.svg)

The interesting part is what *doesn't* improve. Missing allergens, unknown suppliers and stale records can't be fixed by a script. Someone has to check with the kitchen or with procurement. That is exactly where governance comes in: the tool finds the problem and routes it, and a person who owns the data resolves it.

The survivorship rule for duplicates is simple: the most recently updated record wins, empty fields are filled from the other copies, and the most common valid conversion factor is kept.

## How it maps to governance

[`governance/RACI.md`](governance/RACI.md) sets out who is responsible for each part of the item master (data owner, data steward, F&B manager, procurement, IT), plus six plain rules, for example: "No item goes live without a supplier from the supplier table and an allergen entry." Each rule in the code corresponds to one of those responsibilities.

## Project layout

```
data/generate_synthetic.py   messy synthetic item master + suppliers
mdg/rules.py                 data-quality rules (six dimensions)
mdg/score.py                 per-dimension and overall scores
mdg/fix.py                   governed fixes + change log
governance/RACI.md           roles and governance rules
run_demo.py                  end-to-end run and report
tests/                       pytest tests
```

## Limitations

- The data is synthetic. The problems are realistic, but the proportions are my own choice, not measured from any real hotel.
- Fuzzy matching with difflib works for a demo. A real catalogue would need something sturdier and a person to confirm merges.
- The scores treat every issue the same. In practice a missing allergen matters far more than a stale date.

## License

MIT. See [LICENSE](LICENSE). Made by Xana.
