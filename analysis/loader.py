import hashlib

import pandas as pd

from db import market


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


def load_file(path):
    digest = file_sha256(path)

    df = pd.read_csv(path, parse_dates=["date"])
    validated_df, rejected = validate_rows(df)

    market["daily"].create_index([("symbol", 1), ("date", 1)], unique=True)

    validated_df = validated_df.astype(object).where(validated_df.notna(), None)
    records = validated_df.to_dict("records")

    return records, rejected, digest


if __name__ == "__main__":
    records, rejected, sha = load_file("output/NIFTY.csv")
    print(len(records), rejected, sha)
    print(records[0])
