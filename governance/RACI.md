# Who does what with the item master

R = Responsible · A = Accountable · C = Consulted · I = Informed

| Attribute | Data owner (F&B director) | Data steward | F&B manager / chef | Procurement | IT |
|---|---|---|---|---|---|
| Item name and category | A | R | C | C | I |
| Base unit and conversion factor | A | R | C | C | I |
| Allergens | A | C | R | C | I |
| Supplier link | A | C | I | R | I |
| Cost | I | C | I | A/R | I |
| Creating and merging items | A | R | C | C | I |
| System rules and validations | C | C | I | I | A/R |

## Governance rules

1. Every item has one owner, and one golden record per property. Duplicates get merged, not deleted, and the merge is logged.
2. Base units are kg, L or unit. Anything bought in other sizes goes through the conversion factor, never through a new base unit.
3. No item goes live without a supplier from the supplier table and an allergen entry ("none" counts, empty does not).
4. Categories come from a fixed list. New categories need the data owner's approval.
5. Every item is reviewed at least once a year. Anything older is flagged as stale.
6. Every automated fix is written to a change log that the steward can check and reverse.
