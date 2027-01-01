"""Rebuilds the forecast file and charts. Run after adding a new month."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import forecast as f

df = f.load()
rows, info = f.summary(df)
rows.to_csv("forecast.csv", index=False)

def save(name, title):
    plt.title(title, fontsize=15)
    plt.ylabel("Rs lakh crore")
    plt.xticks(rotation=45)
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(f"charts/{name}.png", dpi=150)
    plt.close()

plt.figure(figsize=(11, 5))
plt.plot(df["month"].astype(str), df["value_lakh_cr"], "o-", color="#1d1a2f", label="Actual")
plt.plot(rows["month"].astype(str), rows["value_lakh_cr"], "o--", color="#ff6a3d", label="Forecast")
plt.legend()
save("forecast", "UPI value: actual and forecast")

plt.figure(figsize=(11, 5))
plt.bar(df["month"].astype(str), df["value_lakh_cr"], color="#1d1a2f")
save("actuals", "UPI value by month, 2025 to 2026")

total = info["total_upi_lakh_cr"]
plt.figure(figsize=(7, 5))
plt.bar(["2026 actual", "2027 forecast"], [df.iloc[-12:]["value_lakh_cr"].sum(), total], color=["#1d1a2f", "#ff6a3d"])
save("yearly", "Yearly UPI value")
print(info)

import pandas as pd
t = pd.read_csv("data/synthetic_transactions.csv")
for column in ["category", "user_group", "city", "hour"]:
    plt.figure(figsize=(11, 5))
    counts = t[column].value_counts().sort_index()
    plt.bar(counts.index.astype(str), counts.values, color="#1d1a2f")
    plt.title(f"SYNTHETIC data: payments by {column}")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(f"charts/synthetic_{column}.png", dpi=130)
    plt.close()
