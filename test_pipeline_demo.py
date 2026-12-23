"""Tests for the sanitized Prescription AI pipeline sample."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pipeline_demo import (
    DATA_DIR,
    SYNTHETIC_OCR_TEXT,
    PrescriptionItem,
    build_index,
    extract_items,
    match_item,
    search,
)


def test_extracts_all_synthetic_items():
    items = extract_items(SYNTHETIC_OCR_TEXT)
    assert [i.medication for i in items] == ["Paracetamol", "Amoxicillin", "Cetirizine"]
    assert items[0].strength_mg == 500
    assert items[0].duration_days == 5


def test_matches_against_indexed_sqlite():
    conn = build_index(DATA_DIR / "synthetic_medicines.csv")
    item = PrescriptionItem("Amoxicillin", 250, "one capsule every 12 hours", 7)
    match = match_item(conn, item)
    assert match is not None
    assert match["name_ar"] == "أموكسيسيلين"


def test_unknown_medicine_is_flagged_not_guessed():
    conn = build_index(DATA_DIR / "synthetic_medicines.csv")
    item = PrescriptionItem("Nonexistentdrug", 100, "one tablet daily", 3)
    assert match_item(conn, item) is None


def test_bilingual_search():
    conn = build_index(DATA_DIR / "synthetic_medicines.csv")
    assert search(conn, "Para")
    assert search(conn, "بارا")
