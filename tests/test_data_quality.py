from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_raw_and_clean_counts():
    raw = pd.read_csv(BASE / "orders.csv")
    cleaned = pd.read_csv(BASE / "data" / "processed" / "cleaned_delivered_orders.csv")
    audit = pd.read_csv(BASE / "data" / "processed" / "cleaning_audit.csv")
    assert len(raw) == 340249
    assert len(cleaned) == 316981
    assert audit.iloc[0]["utc_rows"] == 102224


def test_city_standardization():
    cleaned = pd.read_csv(BASE / "data" / "processed" / "cleaned_delivered_orders.csv")
    assert set(cleaned["city"].dropna()) <= {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"}
