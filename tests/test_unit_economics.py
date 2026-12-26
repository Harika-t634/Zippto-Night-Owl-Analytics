from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_store_night_fixed_cost_reconciles():
    reconciliation = pd.read_csv(BASE / "reports" / "STORE_NIGHT_RECONCILIATION.csv").iloc[0]
    assert reconciliation["enabled_stores"] == 16
    assert reconciliation["calendar_night_dates"] == 56
    assert reconciliation["store_nights"] == 896
    assert abs(reconciliation["total_night_store_cost"] - 2060800) < 1e-6


def test_waterfall_contribution_reconciles():
    waterfall = pd.read_csv(BASE / "reports" / "UNIT_ECONOMICS_WATERFALL.csv")
    components = waterfall.set_index("component")["amount"]
    calculated = (
        components["Net revenue"]
        + components["Rider cost"]
        + components["Packaging cost"]
        + components["Night store cost"]
    )
    assert abs(calculated - components["Contribution"]) < 1e-5
