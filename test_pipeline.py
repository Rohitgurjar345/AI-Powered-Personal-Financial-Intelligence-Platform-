"""Run: python3 -m pytest test_pipeline.py -v"""
import pandas as pd
from ingestion.detectors.bank_detector import detect_parser
from ingestion.parsers.hdfc_parser import HDFCParser
from ingestion.parsers.icici_parser import ICICIParser
from ingestion.parsers.sbi_parser import SBIParser
from ingestion.parsers.generic_parser import GenericParser
from ingestion.pipeline import run
from categorization.rules import categorize
from categorization.categorizer import Categorizer


def test_hdfc_detection():
    df = pd.DataFrame({"Date": ["01/01/24"], "Narration": ["x"], "Withdrawal Amt": [0],
                        "Deposit Amt": [0], "Closing Balance": [0]})
    assert isinstance(detect_parser(df), HDFCParser)


def test_icici_detection():
    df = pd.DataFrame({"Transaction Date": ["01/01/24"], "Description": ["x"],
                        "Debit": [0], "Credit": [0], "Balance": [0]})
    assert isinstance(detect_parser(df), ICICIParser)


def test_sbi_detection():
    df = pd.DataFrame({"Txn Date": ["01/01/24"], "Description": ["x"],
                        "Debit": [0], "Credit": [0], "Balance": [0]})
    assert isinstance(detect_parser(df), SBIParser)


def test_generic_fallback():
    df = pd.DataFrame({"Foo": [1], "Bar": [2]})
    assert isinstance(detect_parser(df), GenericParser)


def test_real_hdfc_file_parses():
    txns = run("data/raw/bank.xlsx")
    assert len(txns) > 0
    assert txns[0].bank == "HDFC"
    assert all(t.transaction_id for t in txns)


def test_generic_file_parses_with_correct_signs():
    txns = run("data/raw/Daily_Household_Transactions.csv")
    assert len(txns) > 0
    expenses = [t for t in txns if t.type == "debit"]
    assert all(t.amount < 0 for t in expenses)


def test_dedup_removes_duplicates():
    txns = run("data/raw/bank.xlsx")
    ids = [t.transaction_id for t in txns]
    assert len(ids) == len(set(ids))


def test_rule_categorization():
    cat, conf = categorize("Uber ride to airport")
    assert cat == "travel"
    assert conf == 1.0


def test_rule_categorization_no_match():
    cat, conf = categorize("xyz random text 12345")
    assert cat is None


def test_ml_categorizer_end_to_end():
    c = Categorizer()
    result = c.categorize("Zomato food order")
    assert result["category"] is not None
    assert "confidence" in result
