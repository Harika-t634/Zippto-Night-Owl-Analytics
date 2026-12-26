from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_final_answer_table_has_all_questions():
    answers = pd.read_csv(BASE / "reports" / "12_BUSINESS_ANSWERS_FINAL.csv")
    assert answers["question"].tolist() == list(range(1, 13))
    assert answers["validation_status"].eq("PASS").all()


def test_q7_is_consistent_hyderabad():
    answers = pd.read_csv(BASE / "reports" / "12_BUSINESS_ANSWERS_FINAL.csv")
    q7 = answers.loc[answers["question"] == 7, "answer"].iloc[0]
    md = (BASE / "reports" / "12_BUSINESS_ANSWERS.md").read_text()
    assert q7 == "Hyderabad"
    assert "Hyderabad" in md
