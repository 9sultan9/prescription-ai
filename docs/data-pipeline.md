# Prescription AI — Setup & Data Pipeline Notes

> Sanitized public overview. The sample data in this repository is
> synthetic; no patient data or production datasets are included.
> Interface screenshots will be added once captured with synthetic
> prescriptions.

## The problem with raw files

The capstone started with medicine data in raw CSV/JSON files. Every
search scanned or re-parsed files, bilingual matching was ad hoc, and
response times degraded as the dataset grew past 18,000 medicines.

## Migration to indexed SQLite

1. **Normalize** — unify medicine records into one schema
   (`name_en`, `name_ar`, `strength_mg`, `form`, image reference),
   deduplicating by name + strength + form.
2. **Load** — bulk-insert into SQLite in a single transaction.
3. **Index** — B-tree indexes on English and Arabic name columns turn
   prefix search from a full scan into an indexed lookup.
4. **Verify** — row counts, spot-check known medicines in both
   languages, and confirm image coverage (71% verified in the
   capstone dataset).

Result in the capstone: **20–40x faster search** and a backend that
handled **59,000+ requests** during testing.

## Pipeline stages

```mermaid
flowchart LR
    IMG[Prescription image] --> OCR[Tesseract OCR]
    OCR --> EXTRACT[LLM extraction]
    EXTRACT --> VALIDATE[Structured validation]
    VALIDATE --> MATCH[Medication matching]
    DB[(Indexed SQLite)] --> MATCH
    MATCH --> UI[Bilingual result]
    VALIDATE -->|unparseable| REVIEW[Flag for human review]
```

Key rule: anything the pipeline cannot parse or match is flagged for
review, never guessed. In healthcare UX, a visible "not sure" beats a
confident wrong medicine.

## Reproduce the sample

```bash
python -m src.pipeline_demo
python -m pytest tests -q
```

The sample uses a synthetic OCR transcript and an 8-row synthetic
medicine index to demonstrate extraction, matching, bilingual search,
and the no-match flagging path. Production swaps in Tesseract + LLM
extraction and the full medicine database behind the same stages.
