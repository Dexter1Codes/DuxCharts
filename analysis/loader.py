import hashlib

import pandas as pd


def file_sha256(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        chunk = f.read(8192)
        while chunk:
            h.update(chunk)
            chunk = f.read(8192)

    return h.hexdigest()


def validate_rows(df):
    valid = (
        (df["open"] > 0)
        & (df["close"] > 0)
        & (df["high"] > 0)
        & (df["low"] > 0)
        & (df["high"] >= df["low"])
        & (df["high"] >= df["open"])
        & (df["high"] >= df["close"])
        & (df["low"] <= df["open"])
        & (df["low"] <= df["close"])
    )
    df = df[valid]
    rejected = (~valid).sum()

    return df, rejected


if __name__ == "__main__":
    path = "output/NIFTY.csv"
    print(file_sha256(path))
    df = pd.read_csv(path)
    w, rejected = validate_rows(df)

    valid = len(w)
    print(f"{valid} kept and {rejected} rejected")
