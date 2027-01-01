from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_forecast_has_12_months():
    assert len(client.get("/forecast").json()["months"]) == 12

def test_wrong_month_is_rejected():
    body = {"month": "2030-01", "volume_bn": 1, "value_lakh_cr": 1}
    assert client.post("/actuals", json=body).status_code == 409

def test_negative_value_is_rejected():
    body = {"month": "2027-01", "volume_bn": 1, "value_lakh_cr": -5}
    assert client.post("/actuals", json=body).status_code == 422

def test_synthetic_has_20000_rows():
    assert client.get("/transactions").json()["total"] == 20000

def test_segments_add_up():
    assert sum(r["count"] for r in client.get("/segments/city").json()) == 20000

def test_unknown_segment_is_rejected():
    assert client.get("/segments/name").status_code == 422
