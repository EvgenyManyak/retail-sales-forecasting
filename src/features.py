"""Матрица признаков для direct-прогноза на 28 дней (этапы 6-7)."""

import numpy as np
import pandas as pd


def build_features(series, calendar, snap_col="snap_CA"):
    """Строка дня t содержит только данные не свежее t-28 (правило direct-прогноза).

    series   — дневной ряд продаж (pd.Series с DatetimeIndex)
    calendar — calendar.csv из M5 (колонки date, SNAP_*, event_name_1)
    snap_col — SNAP-колонка штата магазина: SNAP_CA / SNAP_TX / SNAP_WI
    """
    X = pd.DataFrame(index=series.index)
    for h in [28, 35, 42]:
        X[f"lag{h}"] = series.shift(h)
    X["roll28_mean"] = series.shift(28).rolling(28).mean()
    X["roll56_mean"] = series.shift(28).rolling(56).mean()
    X["roll28_std"] = series.shift(28).rolling(28).std()
    X["trend28_56"] = X["roll28_mean"] - X["roll56_mean"]

    cal = calendar.copy()
    cal["date"] = pd.to_datetime(cal["date"])
    cal = cal.set_index("date").reindex(series.index)
    X["dow"] = X.index.dayofweek
    X["is_weekend"] = (X["dow"] >= 5).astype(int)
    X["month"] = X.index.month
    X["week_of_year"] = X.index.isocalendar().week.astype(int)
    X["snap"] = cal[snap_col].astype(int)
    X["is_event"] = cal["event_name_1"].notna().astype(int)
    X["dow_sin"] = np.sin(2 * np.pi * X["dow"] / 7)
    X["dow_cos"] = np.cos(2 * np.pi * X["dow"] / 7)
    X["woy_sin"] = np.sin(2 * np.pi * X["week_of_year"] / 52)
    X["woy_cos"] = np.cos(2 * np.pi * X["week_of_year"] / 52)
    return X