import hashlib
from datetime import datetime, timezone

import pandas as pd
from pymongo import UpdateOne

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
    rejected = int((~valid).sum())

    return df, rejected


def load_file(path):
    digest = file_sha256(path)

    df = pd.read_csv(path, parse_dates=["date"])
    validated_df, rejected = validate_rows(df)

    market["daily"].create_index([("symbol", 1), ("date", 1)], unique=True)

    validated_df = validated_df.astype(object).where(validated_df.notna(), None)
    records = validated_df.to_dict("records")

    ops = [
        UpdateOne({"symbol": r["symbol"], "date": r["date"]}, {"$set": r}, upsert=True)
        for r in records
    ]

    upserted = 0
    modified = 0
    matched = 0
    for i in range(0, len(ops), 5000):
        chunk = ops[i : i + 5000]
        result = market["daily"].bulk_write(chunk, ordered=False)

        upserted += result.upserted_count
        modified += result.modified_count
        matched += result.matched_count

    market["ingestion_log"].insert_one(
        {
            "source": path,
            "sha256": digest,
            "rows_read": len(df),
            "rows_rejected": rejected,
            "upserted": upserted,
            "matched": matched,
            "modified": modified,
            "loaded_at": datetime.now(timezone.utc),
        }
    )

    return {
        "records": len(records),
        "rejected": rejected,
        "digest": digest,
        "upserted": upserted,
        "modified": modified,
        "matched": matched,
    }


if __name__ == "__main__":
    symbols = ["NIFTY", "BANKNIFTY", "HDFCBANK", "ICICIBANK", "RELIANCE", "TCS"]

    for s in symbols:
        final = load_file(f"output/{s}.csv")
        print(final)
