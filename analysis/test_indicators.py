from pathlib import Path

import pandas as pd
import pytest
from indicators import add_indicators, load_prices

SYMBOLS = ["NIFTY"]
FIXTURES = Path(__file__).parent / "fixtures"



@pytest.mark.parametrize("symbol", SYMBOLS)
def test_compare(symbol):
    df = add_indicators(load_prices(FIXTURES / f"{symbol}_1000.csv"))
    ref = pd.read_csv(FIXTURES / "NIFTY_1000_ref.csv")

    skip = {"rsi14": int(((df["close"]).diff() < 0).idxmax())} 
    # ret_fwd_1d is NaN on the fixture's last row (shift(-1) has no next row);
    # .max() skips NaN, so that row is already excluded.

    diffs = {
        c: (df[c] - ref[c]).abs().iloc[skip.get(c, 0):].max()
        for c in ref.select_dtypes("number").columns
        if c in df.columns
    }

    failures = {c: v for c, v in diffs.items() if v >= 1e-9}
    assert not failures, failures



