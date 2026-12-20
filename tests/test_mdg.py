import pandas as pd

from data.generate_synthetic import generate
from mdg.fix import clean
from mdg.rules import normalise_name, run_all, referential_integrity
from mdg.score import score


def test_generator_is_seeded():
    a, _ = generate()
    b, _ = generate()
    pd.testing.assert_frame_equal(a, b)
    assert len(a) == 300


def test_near_duplicate_names_normalise_the_same():
    assert normalise_name("Tomato chopped 2.5kg") == normalise_name("Tomatoes, chopped 2,5 kg")


def test_orphan_supplier_is_flagged():
    items = pd.DataFrame([{"item_id": "X1", "supplier_id": "S999"}, {"item_id": "X2", "supplier_id": "S001"}])
    suppliers = pd.DataFrame({"supplier_id": ["S001"]})
    flagged = referential_integrity(items, suppliers)
    assert list(flagged["item_id"]) == ["X1"]


def test_fixes_improve_overall_score():
    items, suppliers = generate()
    before = score(items, run_all(items, suppliers))
    cleaned, log = clean(items)
    after = score(cleaned, run_all(cleaned, suppliers))
    assert after["overall"] > before["overall"]
    assert after["uniqueness"] == 100.0
    assert not log.empty


def test_units_are_standard_after_cleaning():
    items, _ = generate()
    cleaned, _ = clean(items)
    assert set(cleaned["base_unit"]) <= {"kg", "L", "unit"}
