from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_store_night_reconciliation():
    r = pd.read_csv(BASE / "reports" / "STORE_NIGHT_RECONCILIATION.csv").iloc[0]
    assert r["enabled_stores"] == 16
    assert r["calendar_night_dates"] == 56
    assert r["store_nights"] == 896
    assert abs(r["total_night_store_cost"] - r["sum_allocated_cost"]) < 1e-6


def test_store_night_calendar_covers_all_enabled_stores():
    calendar = pd.read_csv(BASE / "reports" / "STORE_NIGHT_CALENDAR.csv")
    stores = pd.read_csv(BASE / "stores.csv")
    enabled = set(stores.loc[stores["night_enabled"], "store_id"])
    assert set(calendar["store_id"]) == enabled
    assert len(calendar) == len(enabled) * 56
