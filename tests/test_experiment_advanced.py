from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_extended_experiment_includes_required_outcomes():
    r = pd.read_csv(BASE / "reports" / "EXPERIMENT_EXTENDED_RESULTS.csv")
    required = {"converted","overall_orders","night_orders","day_orders","gmv","net_revenue","contribution","aov","refund_rate_pct"}
    assert required <= set(r["metric"])
    assert r["control_n"].min() > 0
    assert r["treatment_n"].min() > 0
    assert r["holm_adjusted_p_value"].dropna().between(0,1).all()


def test_novelty_output_has_all_launch_weeks():
    n = pd.read_csv(BASE / "reports" / "NOVELTY_LIFT.csv")
    assert len(n) == 8
    assert {"control","free_delivery","absolute_lift","relative_lift_pct"} <= set(n.columns)
