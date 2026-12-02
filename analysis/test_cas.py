from pathlib import Path

import pandas as pd

from normalize_cas import CANONICAL, normalize_all

FIXTURES = Path(__file__).parent / "fixtures"
DF = normalize_all(FIXTURES / "cas_raw")


def test_null():
    assert DF["symbol"].notna().all()


def test_duplicate():
    assert DF.duplicated(["symbol", "date"]).sum() == 0


def test_column_match_canonical():
    assert set(DF.columns) == set(CANONICAL)


def test_date_dtype():
    assert pd.api.types.is_datetime64_any_dtype(DF["date"])


def test_len():
    assert len(DF) == 839
