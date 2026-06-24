import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
MPL_CONFIG_DIR = BASE_DIR / ".matplotlib"
MPL_CONFIG_DIR.mkdir(exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(MPL_CONFIG_DIR)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


DATA_PATH = BASE_DIR / "data" / "aapl.nas_1h.csv"
CHARTS_DIR = BASE_DIR / "charts"
OUTPUT_PATH = CHARTS_DIR / "aapl_close_1h.png"


def plot_close_chart():
    df = pd.read_csv(DATA_PATH)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    CHARTS_DIR.mkdir(exist_ok=True)

    plt.figure(figsize=(12, 6))
    plt.plot(df["timestamp"], df["close"], marker="o", linewidth=2)
    plt.title("AAPL.NAS close price - 1h")
    plt.xlabel("Timestamp")
    plt.ylabel("Close")
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH, dpi=150)
    plt.close()

    print(f"Chart guardado en: {OUTPUT_PATH}")


if __name__ == "__main__":
    plot_close_chart()
