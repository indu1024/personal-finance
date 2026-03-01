from __future__ import annotations

import numpy as np
import pandas as pd



def _rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = -delta.clip(upper=0).rolling(period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))



def build_features(df: pd.DataFrame) -> pd.DataFrame:
    feat = df.copy()
    feat["ret_1"] = feat["close"].pct_change(1)
    feat["ret_3"] = feat["close"].pct_change(3)
    feat["ret_6"] = feat["close"].pct_change(6)
    feat["ma_fast"] = feat["close"].rolling(5).mean()
    feat["ma_slow"] = feat["close"].rolling(12).mean()
    feat["ma_ratio"] = feat["ma_fast"] / feat["ma_slow"]
    feat["volatility_6"] = feat["ret_1"].rolling(6).std()
    feat["rsi_14"] = _rsi(feat["close"], 14)

    feat["target"] = (feat["close"].shift(-1) > feat["close"]).astype(int)
    feat = feat.dropna().reset_index(drop=True)
    return feat


FEATURE_COLUMNS = [
    "ret_1",
    "ret_3",
    "ret_6",
    "ma_ratio",
    "volatility_6",
    "rsi_14",
]
