from pathlib import Path

import pandas as pd
import pytest

from cas_stats import add_deviation, deviation_summary, market_daily
from normalize_cas import CANONICAL, normalize_all

FIXTURES = Path(__file__).parent / "fixtures"
DF = normalize_all(FIXTURES / "cas_raw")
DEV = add_deviation(DF.copy())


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


def test_dev_pct_within_price_range():
    assert DEV["abs_dev_pct"].all() <= 3.0 + 1e-9


def test_direction_shares_sum_to_100():
    summary = deviation_summary(DEV)
    total = summary["up"] + summary["down"] + summary["flat"]
    assert total == pytest.approx(100)


def test_market_daily_one_row_per_date():
    assert len(market_daily(DEV)) == DEV["date"].nunique()
