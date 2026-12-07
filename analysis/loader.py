import hashlib
from datetime import datetime, timezone

import pandas as pd
from pymongo import UpdateOne

from cas_stats import add_deviation, market_daily
from db import market
from knn import similar_days


def file_sha256(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        chunk = f.read(8192)
        while chunk:
            h.update(chunk)
            chunk = f.read(8192)

    return h.hexdigest()


def validate_daily_rows(df):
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


def validate_cas_rows(df):
    valid = (df["reference_price"] > 0) & (df["final_price"] > 0)
    df = df[valid]
    rejected = int((~valid).sum())

    return df, rejected


def upsert_records(collection_name, records, key_fields):
    market[collection_name].create_index([(k, 1) for k in key_fields], unique=True)
    ops = [
        UpdateOne({k: r[k] for k in key_fields}, {"$set": r}, upsert=True)
        for r in records
    ]

    upserted = 0
    modified = 0
    matched = 0
    for i in range(0, len(ops), 5000):
        chunk = ops[i : i + 5000]
        result = market[collection_name].bulk_write(chunk, ordered=False)

        upserted += result.upserted_count
        modified += result.modified_count
        matched += result.matched_count

    return {"upserted": upserted, "matched": matched, "modified": modified}


def log_ingestion(source, digest, rows_read, rejected, counts, collection):
    market["ingestion_log"].insert_one(
        {
            "source": source,
            "sha256": digest,
            "rows_read": rows_read,
            "rows_rejected": rejected,
            **counts,
            "loaded_at": datetime.now(timezone.utc),
            "collection": collection,
        }
    )


def to_records(df):
    df = df.astype(object).where(df.notna(), None)
    records = df.to_dict("records")

    return records


def load_daily(path):
    digest = file_sha256(path)

    df = pd.read_csv(path, parse_dates=["date"])
    validated_df, rejected = validate_daily_rows(df)

    records = to_records(validated_df)
    counts = upsert_records("daily", records, ["symbol", "date"])
    log_ingestion(path, digest, len(df), rejected, counts, "daily")

    return {"records": len(records), "rejected": rejected, "digest": digest, **counts}


def load_cas(path):
    digest = file_sha256(path)

    df = pd.read_csv(path, parse_dates=["date"])
    validated_df, rejected = validate_cas_rows(df)

    records = to_records(validated_df)
    counts = upsert_records("cas", records, ["symbol", "date"])
    log_ingestion(path, digest, len(df), rejected, counts, "cas")

    return {"records": len(records), "rejected": rejected, "digest": digest, **counts}


def load_cas_market(path):
    df = pd.read_csv(path, parse_dates=["date"])
    digest = file_sha256(path)
    df = add_deviation(df)

    daily = market_daily(df)
    daily = daily.reset_index()
    rejected = 0

    records = to_records(daily)
    counts = upsert_records("cas_market", records, ["date"])
    log_ingestion(path, digest, len(df), 0, counts, "cas_market")

    return {"records": len(records), "rejected": rejected, "digest": digest, **counts}


def load_similar_days(path):
    digest = file_sha256(path)
    df = pd.read_csv(path, parse_dates=["date"])

    records = []
    skipped = 0

    for q in range(len(df)):
        try:
            neighbours, summary = similar_days(df, q)
        except ValueError:
            skipped += 1
            continue

        records.append(
            {
                "symbol": df["symbol"].iloc[q],
                "date": df["date"].iloc[q],
                "n_neighbours": 20,
                "neighbours": [
                    {
                        "date": df["date"].loc[i],
                        "distance": float(dist),
                        "ret_fwd_1d": float(df["ret_fwd_1d"].loc[i]),
                    }
                    for i, dist in neighbours.items()
                ],
                "summary": {k: float(v) for k, v in summary.items()},
            }
        )

    counts = upsert_records("similar_days", records, ["symbol", "date"])
    log_ingestion(path, digest, len(df), skipped, counts, "similar_days")

    return {"records": len(records), "rejected": skipped, "digest": digest, **counts}


if __name__ == "__main__":
    symbols = ["NIFTY", "BANKNIFTY", "HDFCBANK", "ICICIBANK", "RELIANCE", "TCS"]

    for s in symbols:
        daily = load_daily(f"output/{s}.csv")
        print(daily)

    for s in symbols:
        sim = load_similar_days(f"output/{s}.csv")
        print(sim)

    sim = load_similar_days("output/NIFTY.csv")

    cas = load_cas("output/cas_normalized.csv")
    print(cas)

    cas_market = load_cas_market("output/cas_normalized.csv")
    print(cas_market)
