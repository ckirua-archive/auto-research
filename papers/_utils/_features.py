"""Light microstructure features from Vision aggTrades / bookDepth."""

from __future__ import annotations

import numpy as np
import pandas as pd


def trade_signs(agg: pd.DataFrame) -> pd.Series:
    """Buyer-initiated = +1, seller-initiated = −1 from ``is_buyer_maker``.

    Binance convention: ``is_buyer_maker=True`` ⇒ seller aggressor (sign −1).
    """
    if "is_buyer_maker" not in agg.columns:
        raise KeyError("expected is_buyer_maker column")
    maker = agg["is_buyer_maker"].astype(bool)
    return pd.Series(np.where(maker, -1.0, 1.0), index=agg.index, name="sign")


def signed_volume_bars(
    agg: pd.DataFrame,
    *,
    freq: str = "1min",
    time_col: str = "transact_time",
    qty_col: str = "quantity",
    price_col: str = "price",
) -> pd.DataFrame:
    """Resample aggTrades to bars with signed volume, VWAP, and trade-count.

    Also exposes a crude **microprice proxy**: last trade price in the bar
    (Vision has no live BBO; use ``bookDepth`` imbalance separately).
    """
    df = agg.copy()
    if time_col not in df.columns:
        raise KeyError(time_col)
    df[time_col] = pd.to_datetime(df[time_col], utc=True)
    df = df.set_index(time_col).sort_index()
    signs = trade_signs(df)
    qty = pd.to_numeric(df[qty_col], errors="coerce")
    px = pd.to_numeric(df[price_col], errors="coerce")
    signed_qty = signs * qty
    g = pd.DataFrame(
        {
            "qty": qty,
            "signed_qty": signed_qty,
            "notional": qty * px,
            "px": px,
            "n": 1,
        }
    )
    bars = g.resample(freq).agg(
        volume=("qty", "sum"),
        signed_volume=("signed_qty", "sum"),
        notional=("notional", "sum"),
        n_trades=("n", "sum"),
        close=("px", "last"),
        open=("px", "first"),
        high=("px", "max"),
        low=("px", "min"),
    )
    bars["vwap"] = bars["notional"] / bars["volume"].replace(0, np.nan)
    bars["imbalance"] = bars["signed_volume"] / bars["volume"].replace(0, np.nan)
    return bars.dropna(how="all")


def book_depth_imbalance(
    depth: pd.DataFrame,
    *,
    band_pct: float = 1.0,
    notional_col: str = "notional",
) -> pd.DataFrame:
    """Bid/ask notional imbalance at ±``band_pct`` from mid.

    Vision ``bookDepth`` rows use ``percentage`` in {−5…−1, +1…+5}.
    Imbalance = (bid − ask) / (bid + ask) at the chosen band (default ±1%).
    """
    d = depth.copy()
    d["timestamp"] = pd.to_datetime(d["timestamp"], utc=True)
    d["percentage"] = pd.to_numeric(d["percentage"], errors="coerce")
    d[notional_col] = pd.to_numeric(d[notional_col], errors="coerce")
    bid = (
        d.loc[np.isclose(d["percentage"], -float(band_pct))]
        .groupby("timestamp", sort=True)[notional_col]
        .sum()
        .rename("bid_notional")
    )
    ask = (
        d.loc[np.isclose(d["percentage"], float(band_pct))]
        .groupby("timestamp", sort=True)[notional_col]
        .sum()
        .rename("ask_notional")
    )
    out = pd.concat([bid, ask], axis=1).dropna()
    tot = out["bid_notional"] + out["ask_notional"]
    out["imbalance"] = (out["bid_notional"] - out["ask_notional"]) / tot.replace(0, np.nan)
    out["band_pct"] = float(band_pct)
    return out
