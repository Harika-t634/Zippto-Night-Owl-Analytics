from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_assignment_user_level_unique():
    assigned = pd.read_csv(BASE / "experiment_assignment.csv")
    assert assigned["customer_id"].is_unique
    assert set(assigned["experiment_group"]) <= {"control", "free_delivery"}
    assert assigned["experiment_group"].notna().all()


def test_experiment_results_exist_and_night_lift_matches():
    results = pd.read_csv(BASE / "reports" / "EXPERIMENT_RESULTS.csv")
    night = results.loc[results["metric"] == "night_orders"].iloc[0]
    expected_lift = (night["treatment_estimate"] / night["control_estimate"] - 1) * 100
    assert abs(expected_lift - night["relative_lift_pct"]) < 1e-6
