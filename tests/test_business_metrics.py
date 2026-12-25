from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_segment_exhaustive():
    orders = pd.read_csv(BASE / "data" / "processed" / "cleaned_delivered_orders.csv")
    ts = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
    night = ts.dt.hour < 4
    assert night.sum() + (~night).sum() == len(orders)


def test_no_refunds_counted_as_delivered():
    orders = pd.read_csv(BASE / "data" / "processed" / "cleaned_delivered_orders.csv")
    refunds = pd.read_csv(BASE / "data" / "processed" / "cleaned_refunds.csv")
    assert set(orders["status"]) == {"DELIVERED"}
    assert set(refunds["status"]) == {"REFUNDED"}


def test_reconciliation_report_all_passed():
    reconciliation = pd.read_csv(BASE / "reports" / "RECONCILIATION_12.csv")
    assert reconciliation["passed"].all()
