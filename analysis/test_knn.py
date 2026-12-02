from pathlib import Path

import pytest

from indicators import add_indicators, load_prices
from knn import similar_days

FIXTURES = Path(__file__).parent / "fixtures"
DF = add_indicators(load_prices(FIXTURES / "NIFTY_1000.csv"))
QUERY = 800
NEIGHBOURS, _ = similar_days(DF, QUERY)


def test_no_future_neighbours():
    assert NEIGHBOURS.index.max() < QUERY


def test_excludes_overlapping_window():
    assert set(NEIGHBOURS.index).isdisjoint(range(QUERY - 5, QUERY + 1))


def test_result_unchanged_when_future_removed():
    neighbours, _ = similar_days(DF.iloc[: QUERY + 1], QUERY)
    assert NEIGHBOURS.equals(neighbours)


def test_rejects_query_with_missing_features():
    with pytest.raises(ValueError, match="missing features"):
        similar_days(DF, 10)
