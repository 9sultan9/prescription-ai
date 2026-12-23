# Prescription AI — Bilingual Clinical OCR & Medication Intelligence

Prescription AI is a bilingual Arabic/English medication platform that combines OCR and LLM extraction to help users interpret prescriptions and look up medicines quickly. It was built as a King Saud University capstone project by a team of three.

## Highlights

- Indexed data for **18,000+ medicines**, with 71% verified image coverage.
- Integrated Tesseract OCR with LLM extraction for prescription interpretation.
- Migrated raw CSV/JSON datasets to an indexed relational SQLite architecture.
- Improved search performance by **20–40x** after the database migration.
- Handled **59,000+ backend requests** during testing.

## How it works

```mermaid
flowchart LR
    IMG[Prescription image] --> OCR[Tesseract OCR]
    OCR --> LLM[LLM extraction]
    LLM --> MATCH[Medication matching]
    DB[(Indexed SQLite: 18,000+ medicines)] --> MATCH
    MATCH --> UI[Bilingual Arabic/English interface]
    SEARCH[Medicine search] --> DB
```

## My contribution

Frontend development, AI integration, and Python engineering — including the bilingual user experience, OCR/LLM pipeline integration, and the data-layer migration that made search 20–40x faster.

## Stack

Python · Flask · SQLite · Tesseract OCR · Groq LLaMA · Hugging Face

## Engineering focus

- Bilingual Arabic/English healthcare UX.
- OCR quality and structured extraction from noisy real-world documents.
- Database indexing and query optimization under load.
- Turning raw open datasets into a reliable, searchable product.

---

Built by [Sultan Al-Dawsari](https://github.com/9sultan9), AI Forward Deployed Engineer, with capstone teammates at King Saud University.
