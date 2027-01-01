"""Creates 20,000 SYNTHETIC transactions. Monthly row counts, merchant share and
average amounts follow published figures. Cities, user groups, categories and
hours are assumptions made for practice, not real behaviour."""
import numpy as np
import pandas as pd
import forecast as f

N, MERCHANT_COUNT_SHARE, AVG_MERCHANT, AVG_PERSON = 20000, 0.626, 620, 2331
rng = np.random.default_rng(42)

def pick(options, weights, size):
    return rng.choice(options, size=size, p=np.array(weights) / sum(weights))

year = f.load().query("month.dt.year == 2026")
month = pick(year["month"].astype(str), year["volume_bn"], N)
df = pd.DataFrame({"month": month})
days = pd.PeriodIndex(month, freq="M").days_in_month
df["date"] = [f"{m}-{rng.integers(1, d + 1):02d}" for m, d in zip(month, days)]
df["hour"] = pick(range(6, 24), [2,4,8,9,7,7,9,10,7,6,7,9,11,11,9,7,4,2], N)
df["city"] = pick(["Mumbai","Delhi","Bengaluru","Pune","Hyderabad","Chennai","Lucknow","Jaipur"], [22,18,17,10,11,10,6,6], N)
df["user_group"] = pick(["Corporate","Student","Working person","Home maker","Business owner"], [25,18,32,13,12], N)
df["type"] = pick(["P2M","P2P"], [MERCHANT_COUNT_SHARE, 1 - MERCHANT_COUNT_SHARE], N)
merchant = df["type"] == "P2M"
df["category"] = "Money transfer"
df.loc[merchant, "category"] = pick(["Chai and snacks","Vegetables","Street cart","Transport","Groceries","Online shopping","Bills"], [18,14,12,13,23,12,8], int(merchant.sum()))
df["channel"] = np.where(merchant, "QR scan", "Phone or UPI ID")
df.loc[df["category"].isin(["Online shopping","Bills"]), "channel"] = "Online"
size = {"Chai and snacks":0.12,"Vegetables":0.25,"Street cart":0.15,"Transport":0.3,"Groceries":1,"Online shopping":3,"Bills":2.5,"Money transfer":1}
amount = rng.lognormal(0, 0.9, N) * df["category"].map(size)
for mask, target in [(merchant, AVG_MERCHANT), (~merchant, AVG_PERSON)]:
    amount[mask] *= target / amount[mask].mean()
df["amount_rs"] = amount.round(2).clip(lower=1)
df = df.drop(columns="month").sort_values(["date","hour"]).reset_index(drop=True)
df.insert(0, "txn_id", [f"SYN{i:05d}" for i in range(1, N + 1)])
df.to_csv("data/synthetic_transactions.csv", index=False)
print(len(df), df.groupby("type")["amount_rs"].mean().round(0).to_dict())
