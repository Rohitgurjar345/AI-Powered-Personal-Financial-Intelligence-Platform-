import os
from ingestion.extractors import csv_extractor, excel_extractor, pdf_extractor
from ingestion.detectors.bank_detector import detect_parser
from ingestion.cleaning.narration_cleaner import clean as clean_narration
from ingestion.cleaning.deduplicator import dedupe

_EXTRACTORS = {
    ".csv": (csv_extractor.extract, "csv"),
    ".xlsx": (excel_extractor.extract, "xlsx"),
    ".xls": (excel_extractor.extract, "xlsx"),
    ".pdf": (pdf_extractor.extract, "pdf"),
}


def run(filepath: str) -> list:
    """detect format -> extract -> detect bank -> parse -> clean -> dedupe"""
    ext = os.path.splitext(filepath)[1].lower()
    if ext not in _EXTRACTORS:
        raise ValueError(f"Unsupported file format: {ext}")

    extract_fn, source_format = _EXTRACTORS[ext]
    df = extract_fn(filepath)

    parser = detect_parser(df)
    source_file = os.path.basename(filepath)
    transactions = parser.parse(df, source_file, source_format)

    for t in transactions:
        t.clean_narration = clean_narration(t.raw_narration)

    transactions = dedupe(transactions)
    return transactions


if __name__ == "__main__":
    import sys
    txns = run(sys.argv[1])
    print(f"Parsed {len(txns)} transactions, bank={txns[0].bank if txns else 'N/A'}")
    for t in txns[:3]:
        print(t.to_dict())
