# Modules 1 & 2 — Ingestion + Categorization (backend only, no frontend)

## Setup
```
pip install -r requirements.txt
```

## Module 1 — Ingestion & Parsing
Detects format (CSV/XLSX/PDF) and bank (HDFC/ICICI/SBI/generic fallback),
parses into a canonical `Transaction` schema, cleans narration text, dedupes.

```
python3 -m ingestion.pipeline data/raw/bank.xlsx
```

- Confirmed working against real data: `bank.xlsx` (99,629 txns, auto-detected as HDFC).
- HDFC/ICICI/SBI parsers are built from each bank's **publicly documented**
  statement-export column layout (no real sample files exist for ICICI/SBI —
  flagged, untested against a live ICICI/SBI export; unit tests use synthetic
  fixtures matching the documented format).
- PDF support requires text-layer PDFs. Scanned/image statements need OCR,
  not yet implemented — no sample scanned PDF was available to build against.

## Module 2 — Categorization
Rule engine (keyword match, instant, confidence=1.0) runs first. Anything it
misses falls to a TF-IDF + Logistic Regression classifier (trained on 2,000
labeled narrations, 9 categories). Predictions below 0.55 confidence are
flagged `low_confidence` for user review instead of guessing silently.

Train (already run once, model saved to `data/models/`):
```
python3 -m categorization.train
```

Use:
```python
from categorization.categorizer import Categorizer
c = Categorizer()
c.categorize("Zomato food order")
# {'category': 'food', 'confidence': 1.0, 'source': 'rule'}
```

**Honest caveat:** test accuracy on the training datasets is 100% — expected,
since those are templated/synthetic (merchant name = category, always). Real
messy narrations (tested against `Daily_Household_Transactions.csv`) score
much lower and correctly get flagged `low_confidence` rather than mis-guessed
— see test run output. More real labeled data will improve this over time;
the rule layer + confidence threshold are there specifically to keep wrong
guesses from slipping through silently.

Embedder is pluggable (`categorization/embedder.py`) — swapping TF-IDF for
SBERT later is a new class, not a rewrite.

## Tests
```
python3 -m pytest test_pipeline.py -v
```
10/10 passing — bank detection (all 3 banks + fallback), real-file parsing,
sign-convention correctness, dedup, rule + ML categorization.

## Structure
```
ingestion/
  schema.py                  # canonical Transaction dataclass
  extractors/                # csv / excel / pdf -> DataFrame
  detectors/bank_detector.py # fingerprint match -> parser
  parsers/                   # hdfc / icici / sbi / generic
  cleaning/                  # narration_cleaner, deduplicator
  pipeline.py                # orchestrates the above
categorization/
  rules.py                   # keyword rules (editable dict)
  embedder.py                # pluggable interface, TF-IDF default
  classifier.py               # LogisticRegression wrapper
  train.py                    # merges labeled datasets, trains, saves
  categorizer.py               # rules-first, ML-fallback orchestrator
data/raw/                    # your uploaded datasets
data/models/                 # trained tfidf_vectorizer.joblib, logreg_model.joblib
```
# AI-Powered-Personal-Financial-Intelligence-Platform-
