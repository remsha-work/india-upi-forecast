"""REST API.  Run:  uvicorn api:app --reload   then open /docs"""
from typing import Literal
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
import forecast as f

SYNTHETIC = "data/synthetic_transactions.csv"

app = FastAPI(title="UPI Spend Forecast API")

class Month(BaseModel):
    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", examples=["2027-01"])
    volume_bn: float = Field(gt=0)
    value_lakh_cr: float = Field(gt=0)

def records(df):
    return df.assign(month=df["month"].astype(str)).to_dict("records")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/actuals")
def actuals():
    return records(f.load())

@app.get("/forecast")
def get_forecast():
    rows, info = f.summary(f.load())
    return {**info, "months": records(rows)}

@app.post("/actuals", status_code=201)
def add_month(new: Month):
    df = f.load()
    expected = str(df["month"].iloc[-1] + 1)
    if new.month != expected:
        raise HTTPException(409, f"Next month must be {expected}")
    with open(f.DATA, "a") as file:
        file.write(f"{new.month},{new.volume_bn},{new.value_lakh_cr}\n")
    return {"added": new.month}

@app.get("/transactions")
def transactions(city: str | None = None, user_group: str | None = None,
                 limit: int = Query(20, ge=1, le=500), offset: int = Query(0, ge=0)):
    """Synthetic sample rows, with filters and paging."""
    df = pd.read_csv(SYNTHETIC)
    if city:
        df = df[df["city"] == city]
    if user_group:
        df = df[df["user_group"] == user_group]
    return {"total": len(df), "rows": df.iloc[offset:offset + limit].to_dict("records")}

@app.get("/segments/{column}")
def segments(column: Literal["city", "user_group", "category", "channel", "hour"]):
    table = pd.read_csv(SYNTHETIC).groupby(column)["amount_rs"].agg(["count", "sum", "mean"])
    return table.round(2).reset_index().to_dict("records")
