from datetime import datetime, timedelta, timezone
from pathlib import Path

import MetaTrader5 as mt5
import pandas as pd

from config import APPLE_SYMBOL, DATA_DAYS_BACK, MT5_ENDPOINT, TIMEFRAME


BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / "claves.env"
DATA_DIR = BASE_DIR / "data"


def load_env(path):
    values = {}

    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo de claves: {path}")

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")

    return values


def get_timeframe(timeframe):
    timeframe_map = {
        "1m": mt5.TIMEFRAME_M1,
        "5m": mt5.TIMEFRAME_M5,
        "15m": mt5.TIMEFRAME_M15,
        "30m": mt5.TIMEFRAME_M30,
        "1h": mt5.TIMEFRAME_H1,
        "4h": mt5.TIMEFRAME_H4,
        "1d": mt5.TIMEFRAME_D1,
    }

    normalized = timeframe.strip().lower()

    if normalized not in timeframe_map:
        raise ValueError(f"TIMEFRAME no soportado: {timeframe!r}")

    return timeframe_map[normalized], normalized


def connect_mt5():
    env = load_env(ENV_PATH)
    login = int(env["MT5_LOGIN"])
    password = env["MT5_PASSWORD"]

    connected = mt5.initialize(
        login=login,
        password=password,
        server=MT5_ENDPOINT,
        timeout=10000,
    )

    if not connected:
        raise RuntimeError(f"No se pudo conectar a MT5: {mt5.last_error()}")


def resolve_symbol(symbol):
    if mt5.symbol_select(symbol, True):
        return symbol

    matches = mt5.symbols_get(f"*{symbol}*") or []

    for item in matches:
        if mt5.symbol_select(item.name, True):
            return item.name

    raise RuntimeError(f"No se encontro el simbolo de Apple en MT5: {symbol}")


def download_apple_data():
    timeframe, timeframe_label = get_timeframe(TIMEFRAME)
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=DATA_DAYS_BACK)

    connect_mt5()

    try:
        symbol = resolve_symbol(APPLE_SYMBOL)
        rates = mt5.copy_rates_range(symbol, timeframe, start_date, end_date)

        if rates is None or len(rates) == 0:
            raise RuntimeError(f"No se descargaron datos para {symbol}: {mt5.last_error()}")

        df = pd.DataFrame(rates)
        df["timestamp"] = pd.to_datetime(df["time"], unit="s", utc=True)
        df["volume"] = df["tick_volume"]
        df["vwap"] = (df["high"] + df["low"] + df["close"]) / 3
        df = df[["timestamp", "open", "close", "high", "low", "volume", "vwap"]]

        DATA_DIR.mkdir(exist_ok=True)
        output_path = DATA_DIR / f"{symbol.lower()}_{timeframe_label}.csv"
        df.to_csv(output_path, index=False)

        print(f"Datos descargados: {len(df)} velas")
        print(f"Simbolo: {symbol}")
        print(f"Timeframe: {timeframe_label}")
        print(f"Archivo: {output_path}")
    finally:
        mt5.shutdown()


if __name__ == "__main__":
    try:
        download_apple_data()
    except Exception as error:
        print(f"Error: {error}")
