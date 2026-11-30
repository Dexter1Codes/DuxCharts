from pathlib import Path
import pandas as pd

ALIASES = {
    "SYMBOL": "symbol",
    "TRADE DATE": "date",
    "REFERENCE PRICE": "reference_price",
    "LOWER BAND": "lower_band",
    "UPPER BAND": "upper_band",
    "BEST BID QTY": "best_bid_qty",
    "BEST BID PRICE": "best_bid_price",
    "BEST ASK PRICE": "best_ask_price",
    "BEST ASK QTY": "best_ask_qty",
    "IEQ": "ieq",
    "IEP": "iep",
    "CHNG": "change",
    "CHANGE": "change",
    "%CHNG": "pct_change",
    "%CHANGE": "pct_change",
    "FINAL PRICE": "final_price",
    "FINAL QUANTITY": "final_volume",
    "FINAL VOLUME": "final_volume",
    "VALUE (₹ CRORES)": "value_cr",
    "INDICATIVE IMBALANCE QUANTITY AT EQUILIBRIUM PRICE": "imbalance_at_eq",
    "INDICATIVE IMBALANCE QUANTITY AT MARKET ORDER": "imbalance_at_mkt",
}

CANONICAL = list(dict.fromkeys(ALIASES.values()))


def read_cas_file(path):
    df = pd.read_csv(path, encoding="utf-8-sig", thousands=",", na_values="-")
    date = Path(path).stem.split("-")

    df.columns = df.columns.str.strip().str.upper()
    df = df.rename(columns=ALIASES)

    return df


if __name__ == "__main__":
    headers = set()
    for p in Path("data/cas/raw").glob("*.csv"):
        df = read_cas_file(p)
        headers.update(df.columns)

    print(f"{sorted(headers)}\n")
    print(CANONICAL)
