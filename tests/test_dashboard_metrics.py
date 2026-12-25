from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_dashboard_source_exists():
    orders = pd.read_csv(BASE / "data" / "processed" / "cleaned_delivered_orders.csv")
    refunds = pd.read_csv(BASE / "data" / "processed" / "cleaned_refunds.csv")
    assert "gmv" in orders
    assert "gmv" in refunds
    assert (BASE / "app.py").exists()
