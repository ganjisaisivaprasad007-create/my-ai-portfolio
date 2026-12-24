import os
import random

import pandas as pd

# Fixed seed so every run creates the exact same synthetic dataset.
SEED = 42
NUM_DAYS = 260  # >= 250 business days per symbol
START_DATE = "2025-01-02"
OUTPUT_PATH = os.path.join("data", "stock_prices.csv")

# Four synthetic symbols with distinct drift, volatility, and volume profiles.
# SPLT includes a simulated 50% single-day drop (2-for-1 stock split) on day index 130.
SYMBOLS = [
    {"symbol": "CALM", "start_price": 85.0, "drift": 0.0003, "vol": 0.007, "base_vol": 650_000, "split_idx": None},
    {"symbol": "ALPH", "start_price": 140.0, "drift": 0.0006, "vol": 0.015, "base_vol": 1_800_000, "split_idx": None},
    {"symbol": "VOLT", "start_price": 62.0, "drift": 0.0004, "vol": 0.031, "base_vol": 3_200_000, "split_idx": None},
    {"symbol": "SPLT", "start_price": 220.0, "drift": 0.0005, "vol": 0.014, "base_vol": 1_250_000, "split_idx": 130},
]


def generate_dataset():
    rng = random.Random(SEED)
    dates = pd.bdate_range(start=START_DATE, periods=NUM_DAYS)
    rows = []

    for cfg in SYMBOLS:
        prev_close = cfg["start_price"]
        for idx, dt in enumerate(dates):
            if cfg["split_idx"] is not None and idx == cfg["split_idx"]:
                # Exact 50% drop from previous close to simulate a stock split.
                close_price = round(prev_close * 0.5, 2)
                open_price = round(close_price * (1.0 + rng.uniform(-0.004, 0.004)), 2)
                volume = int(cfg["base_vol"] * rng.uniform(1.8, 2.4))
            else:
                daily_ret = rng.gauss(cfg["drift"], cfg["vol"])
                # Keep normal synthetic days away from the split threshold.
                daily_ret = max(min(daily_ret, 0.14), -0.14)
                gap = rng.gauss(0.0, cfg["vol"] * 0.25)
                open_price = round(max(1.0, prev_close * (1.0 + gap)), 2)
                close_price = round(max(1.0, prev_close * (1.0 + daily_ret)), 2)
                vol_mult = 0.7 + abs(daily_ret) / max(cfg["vol"], 0.005) * 0.35 + rng.uniform(0.0, 0.4)
                if cfg["split_idx"] is not None and idx > cfg["split_idx"]:
                    vol_mult *= 1.9  # Higher share volume after a split
                volume = int(round(cfg["base_vol"] * vol_mult))

            # Guarantee high >= max(open, close) and low <= min(open, close).
            top = max(open_price, close_price)
            bottom = min(open_price, close_price)
            high_price = round(top * (1.0 + rng.uniform(0.001, max(0.004, cfg["vol"] * 0.8))), 2)
            low_price = round(max(0.5, bottom * (1.0 - rng.uniform(0.001, max(0.004, cfg["vol"] * 0.8)))), 2)
            high_price = max(high_price, top)
            low_price = min(low_price, bottom)

            rows.append(
                {
                    "date": dt.strftime("%Y-%m-%d"),
                    "symbol": cfg["symbol"],
                    "open": open_price,
                    "high": high_price,
                    "low": low_price,
                    "close": close_price,
                    "volume": int(volume),
                }
            )
            prev_close = close_price

    df = pd.DataFrame(rows, columns=["date", "symbol", "open", "high", "low", "close", "volume"])
    df = df.sort_values(["date", "symbol"]).reset_index(drop=True)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved {len(df)} rows ({len(SYMBOLS)} symbols x {NUM_DAYS} business days) to {OUTPUT_PATH}")


if __name__ == "__main__":
    generate_dataset()
