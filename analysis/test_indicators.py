import pandas as pd
import pytest
from indicators import add_indicators, load_prices

SYMBOLS = ["NIFTY", "BANKNIFTY", "HDFCBANK", "ICICIBANK", "RELIANCE", "TCS"]



@pytest.mark.parametrize("symbol", SYMBOLS)
def test_compare(symbol):
    df = add_indicators(load_prices(f"data/canonical/{symbol}.csv"))
    ref = pd.read_csv(f"data/reference/indicators/{symbol}.csv")

    skip = {"rsi14": int(((df["close"]).diff() < 0).idxmax())}

    diffs = {
        c: (df[c] - ref[c]).abs().iloc[skip.get(c, 0):].max()
        for c in ref.select_dtypes("number").columns
        if c in df.columns
    }
    failures = {c: v for c, v in diffs.items() if v >= 1e-9}
    assert not failures, failures



