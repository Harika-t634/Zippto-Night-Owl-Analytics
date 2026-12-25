from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_store_night_cost_output():
    costs = pd.read_csv(BASE / "reports" / "STORE_NIGHT_COSTS.csv")
    row = costs.iloc[0]
    assert row["enabled_store_nights"] > 0
    assert row["night_store_cost_per_night_order"] > 0
    assert row["total_night_store_cost"] == row["enabled_store_nights"] * 2300
