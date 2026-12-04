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
        "up: ": (dev_pct > 0).mean() * 100,
        "down: ": (dev_pct < 0).mean() * 100,
        "flat: ": (dev_pct == 0).mean() * 100,
    }

    return {
        "mean: ": mean,
        "median: ": median,
        "maximum: ": maximum,
        "percentile90th: ": p90,
        "percentile99th: ": p99,
        **t_hold_share,
        **direction_split,
    }


if __name__ == "__main__":
    path = "output/cas_normalized.csv"
    df = pd.read_csv(path)
    df = add_deviation(df)

    summary = deviation_summary(df)

    for key, value in summary.items():
        print(f"{key:14} {value:.4f}")
