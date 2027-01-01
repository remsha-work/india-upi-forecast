"""Forecasts monthly UPI value from 24 months of published totals.
Two methods are compared on hidden months; the more accurate one is used."""
import numpy as np
import pandas as pd

DATA = "data/upi_monthly.csv"
MERCHANT_SHARE = 0.308   # merchant share of value, November 2026 only

def load(path=DATA):
    df = pd.read_csv(path)
    df["month"] = pd.PeriodIndex(df["month"], freq="M")
    return df.sort_values("month").reset_index(drop=True)

def future_months(train, n):
    return pd.period_range(train["month"].iloc[-1] + 1, periods=n, freq="M")

def trend_line(train, n):
    """Straight line through the average daily value."""
    daily = train["value_lakh_cr"] / train["month"].dt.days_in_month
    slope, start = np.polyfit(np.arange(len(train)), daily, 1)
    return (start + slope * np.arange(len(train), len(train) + n)) * future_months(train, n).days_in_month.to_numpy()

def yearly_growth(train, n):
    """Same month last year x the average growth of the latest 3 months."""
    v = train["value_lakh_cr"].to_numpy()
    growth = np.mean(v[-3:] / v[-15:-12])
    history = list(v)
    for _ in range(n):
        history.append(history[-12] * growth)
    return np.array(history[-n:])

METHODS = {"trend_line": trend_line, "yearly_growth": yearly_growth}

def backtest(df, method, hold=6):
    guess = method(df.iloc[:-hold], hold)
    real = df["value_lakh_cr"].iloc[-hold:].to_numpy()
    return float(np.mean(np.abs(guess - real) / real) * 100)

def summary(df):
    errors = {name: round(backtest(df, m), 2) for name, m in METHODS.items()}
    best = min(errors, key=errors.get)
    out = pd.DataFrame({"month": future_months(df, 12), "value_lakh_cr": np.round(METHODS[best](df, 12), 2)})
    total = float(out["value_lakh_cr"].sum())
    return out, {
        "period": f"{out['month'].iloc[0]} to {out['month'].iloc[-1]}",
        "method": best,
        "backtest_error_percent": errors,
        "total_upi_lakh_cr": round(total, 1),
        "other_method_lakh_cr": {n: round(float(m(df, 12).sum()), 1) for n, m in METHODS.items() if n != best},
        "merchant_estimate_lakh_cr": round(total * MERCHANT_SHARE, 1),
    }
