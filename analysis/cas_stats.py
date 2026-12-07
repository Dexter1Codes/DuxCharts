import pandas as pd


def add_deviation(df):
    df["dev_pct"] = (
        (df["final_price"] - df["reference_price"]) / df["reference_price"]
    ) * 100
    dev_pct = df["dev_pct"]
    df["abs_dev_pct"] = dev_pct.abs()

    return df


def deviation_summary(df):
    dev_pct = df["dev_pct"]
    abs_dev_pct = df["abs_dev_pct"]

    mean = abs_dev_pct.mean()
    median = abs_dev_pct.median()
    maximum = abs_dev_pct.max()
    p90 = abs_dev_pct.quantile(0.9)
    p99 = abs_dev_pct.quantile(0.99)

    threshold = [0.25, 0.5, 1, 2]
    t_hold_share = {f"above_{t}": (abs_dev_pct > t).mean() * 100 for t in threshold}

    direction_split = {
        "up": (dev_pct > 0).mean() * 100,
        "down": (dev_pct < 0).mean() * 100,
        "flat": (dev_pct == 0).mean() * 100,
    }

    return {
        "mean": mean,
        "median": median,
        "maximum": maximum,
        "percentile90th": p90,
        "percentile99th": p99,
        **t_hold_share,
        **direction_split,
    }


def market_daily(df):
    df["above"] = df["dev_pct"] > 0

    daily = df.groupby("date").agg(
        n_stocks=("symbol", "count"),
        mkt_mean_dev_pct=("dev_pct", "mean"),
        mkt_median_dev_pct=("dev_pct", "median"),
        mkt_mean_abs_dev_pct=("abs_dev_pct", "mean"),
        pct_closing_above_ref=("above", "mean"),
        total_auction_value_cr=("value_cr", "sum"),
    )
    daily["pct_closing_above_ref"] *= 100

    return daily


def join_daily(cas_df):
    dailies = []
    symbols = ["BANKNIFTY", "HDFCBANK", "ICICIBANK", "NIFTY", "RELIANCE", "TCS"]
    for s in symbols:
        df = pd.read_csv(f"output/{s}.csv", parse_dates=["date"])
        dailies.append(df)

    all_dailies_df = pd.concat(dailies, ignore_index=True)
    merged = pd.merge(cas_df, all_dailies_df, on=["symbol", "date"], how="inner")

    return merged


def check_join(merged):
    return {
        "length": len(merged),
        "unique_symbols": merged["symbol"].nunique(),
        "close is same as final_price": (
            merged["close"] == merged["final_price"]
        ).sum(),
        "the diff": (merged["close"] - merged["final_price"]).abs().mean(),
    }


def per_symbol(merged):
    merged["auction_share_pct"] = (merged["final_volume"] / merged["volume"]) * 100

    auction_distri = merged.groupby("symbol")["auction_share_pct"].mean()

    return auction_distri


if __name__ == "__main__":
    path = "output/cas_normalized.csv"
    df = pd.read_csv(path, parse_dates=["date"])
    df = add_deviation(df)

    market = market_daily(df)
    merged = join_daily(df)

    dev_summary = deviation_summary(df)
    merged_summary = check_join(merged)

    auction_distri = per_symbol(merged)

    print("DEVIATION METRICS\n\n")
    for key, value in dev_summary.items():
        print(f"{key:14} {value:.4f}\n")

    print("MARKET DF: \n\n", market.head(10))

    print("MERGED METRICS: \n\n")
    for key, value in merged_summary.items():
        print(f"{key} {value}\n")

    print("AUCTION DISTRIBUTION: \n", auction_distri)
