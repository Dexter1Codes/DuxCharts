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
    df.columns = df.columns.str.strip().str.upper()
    df = df.rename(columns=ALIASES)

    parts = Path(path).stem.split("_")[0].split("-")
    date = "-".join(parts[-3:])
    df["date"] = pd.to_datetime(date, format="%d-%b-%Y")

    len_before_drop = len(df)
    df = df.dropna(subset=["symbol"])
    len_after_drop = len(df)

    if len_before_drop != len_after_drop:
        print(f"skipped {len_before_drop - len_after_drop} empty record in {path}")

    unknown = set(df.columns) - set(CANONICAL)
    if unknown:
        raise ValueError(
            f"the columns {unknown} are unknown and are in the file: {path}"
        )

    return df


def normalize_all(folder):
    frames = []
    paths = sorted(Path(folder).glob("*.csv"))
    for p in paths:
        frames.append(read_cas_file(p))

    df = pd.concat(frames, ignore_index=True)
    df = df[CANONICAL]

    return df


if __name__ == "__main__":
    Path("output").mkdir(exist_ok=True)
    df = normalize_all("data/cas/raw")
    df.to_csv("output/cas_normalized.csv", index=False)

    print(
        f"the length of the normalized file is: {len(df)} \nThe symbols are: {df['symbol'].nunique()} \nall the dates in order are:{df['date'].nunique()}"
    )
