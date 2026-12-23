"""Sanitized public sample of the Prescription AI pipeline.

The capstone platform combines Tesseract OCR with LLM extraction to
interpret bilingual Arabic/English prescriptions and match medicines
against an indexed SQLite database of 18,000+ medicines.

This sample demonstrates the pipeline stages with fully synthetic data
and zero dependencies:

1. OCR text intake     -- a synthetic OCR transcript (no patient data)
                          stands in for Tesseract output.
2. Structured extraction -- medication, strength, frequency, and
                          duration parsed into records; in production
                          an LLM performs this step and the parser
                          validates its output shape.
3. Medication matching -- extracted names matched against a small
                          synthetic medicine index in SQLite, the same
                          indexed-relational approach that replaced raw
                          CSV/JSON scans in the capstone.
4. Bilingual result    -- matched medicines rendered in English and
                          Arabic for the interface.

Run it with:

    python -m src.pipeline_demo
"""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

# Synthetic OCR transcript — invented patient-free example text.
SYNTHETIC_OCR_TEXT = """
Rx
1. Paracetamol 500mg - one tablet every 8 hours for 5 days
2. Amoxicillin 250mg - one capsule every 12 hours for 7 days
3. Cetirizine 10mg - one tablet daily at night for 14 days
"""


@dataclass
class PrescriptionItem:
    medication: str
    strength_mg: int
    frequency: str
    duration_days: int


ITEM_PATTERN = re.compile(
    r"(?P<med>[A-Z][a-z]+)\s+(?P<strength>\d+)mg\s*-\s*"
    r"(?P<freq>one \w+(?: every \d+ hours| daily at night| daily))"
    r"\s+for (?P<days>\d+) days"
)


def extract_items(ocr_text: str) -> list[PrescriptionItem]:
    """Parse structured items from OCR text.

    Production uses LLM extraction for noisy handwriting; this
    deterministic parser shows the validated record shape the rest of
    the pipeline consumes, and rejects lines it cannot parse instead
    of guessing.
    """
    return [
        PrescriptionItem(
            medication=m.group("med"),
            strength_mg=int(m.group("strength")),
            frequency=m.group("freq"),
            duration_days=int(m.group("days")),
        )
        for m in ITEM_PATTERN.finditer(ocr_text)
    ]


def build_index(csv_path: Path) -> sqlite3.Connection:
    """Load the synthetic medicine CSV into indexed SQLite.

    Mirrors the capstone migration from raw CSV/JSON files to an
    indexed relational store — the change behind the 20-40x search
    improvement.
    """
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE medicines ("
        "name_en TEXT, name_ar TEXT, strength_mg INTEGER, form TEXT)"
    )
    rows = [
        line.split(",")
        for line in csv_path.read_text(encoding="utf-8").strip().splitlines()[1:]
    ]
    conn.executemany("INSERT INTO medicines VALUES (?, ?, ?, ?)", rows)
    conn.execute("CREATE INDEX idx_medicines_name ON medicines(name_en)")
    conn.execute("CREATE INDEX idx_medicines_name_ar ON medicines(name_ar)")
    return conn


def match_item(conn: sqlite3.Connection, item: PrescriptionItem) -> dict | None:
    row = conn.execute(
        "SELECT name_en, name_ar, strength_mg, form FROM medicines "
        "WHERE name_en = ? AND strength_mg = ?",
        (item.medication, item.strength_mg),
    ).fetchone()
    if row is None:
        return None
    return {"name_en": row[0], "name_ar": row[1], "strength_mg": row[2], "form": row[3]}


def search(conn: sqlite3.Connection, query: str) -> list[tuple]:
    """Bilingual prefix search over the indexed medicine table."""
    return conn.execute(
        "SELECT name_en, name_ar, strength_mg, form FROM medicines "
        "WHERE name_en LIKE ? OR name_ar LIKE ? ORDER BY name_en",
        (f"{query}%", f"{query}%"),
    ).fetchall()


def main() -> None:
    items = extract_items(SYNTHETIC_OCR_TEXT)
    conn = build_index(DATA_DIR / "synthetic_medicines.csv")
    print(f"Extracted {len(items)} items from synthetic OCR text:\n")
    for item in items:
        match = match_item(conn, item)
        if match:
            print(
                f"- {match['name_en']} ({match['name_ar']}) "
                f"{match['strength_mg']}mg {match['form']} — "
                f"{item.frequency}, {item.duration_days} days"
            )
        else:
            print(f"- {item.medication} {item.strength_mg}mg — NO MATCH, flag for review")
    print("\nBilingual search demo:")
    for query in ("Para", "بارا"):
        print(f"  {query!r} -> {search(conn, query)}")


if __name__ == "__main__":
    main()
