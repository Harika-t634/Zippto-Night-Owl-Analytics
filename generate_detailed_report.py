from pathlib import Path
import re
import shutil

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
OUT = REPORTS / "DETAILED_ANALYTICAL_REPORT.pdf"
PUBLIC_OUT = BASE / "docs" / "reports" / OUT.name

segment = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_SEGMENT.csv").set_index("segment")
waterfall = pd.read_csv(REPORTS / "UNIT_ECONOMICS_WATERFALL.csv")
city = pd.read_csv(REPORTS / "NET_GMV_BY_CITY.csv").sort_values("rank")
night_city = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_NIGHT_CITY.csv")
answers = pd.read_csv(REPORTS / "12_BUSINESS_ANSWERS_FINAL.csv")
experiment = pd.read_csv(REPORTS / "EXPERIMENT_EXTENDED_RESULTS.csv").set_index("metric")
randomization = pd.read_csv(REPORTS / "RANDOMIZATION_VALIDATION.csv").iloc[0]
novelty = pd.read_csv(REPORTS / "NOVELTY_LIFT.csv")
data_quality = pd.read_csv(REPORTS / "PHASE1_BEFORE_AFTER.csv")
store = pd.read_csv(REPORTS / "STORE_NIGHT_RECONCILIATION.csv").iloc[0]

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=19, leading=23, textColor=colors.HexColor("#17365D"), spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="ReportSubtitle", parent=styles["BodyText"], fontSize=9, leading=12,
    textColor=colors.HexColor("#435267"), spaceAfter=9,
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading1"], fontSize=13, leading=16,
    textColor=colors.HexColor("#17365D"), spaceBefore=9, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="SmallReport", parent=styles["BodyText"], fontSize=8.5, leading=11,
    alignment=TA_LEFT, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="Cell", parent=styles["BodyText"], fontSize=7.5, leading=9,
))
styles.add(ParagraphStyle(
    name="CellHead", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=7.5, leading=9, textColor=colors.white,
))

NAVY = colors.HexColor("#17365D")
PALE = colors.HexColor("#EEF3F8")
story = []


def section(title):
    story.append(Paragraph(title, styles["Section"]))


def paragraph(text, style="SmallReport"):
    story.append(Paragraph(text, styles[style]))


def inr(value, decimals=0):
    return f"INR {float(value):,.{decimals}f}"


def pct(value, decimals=2):
    return f"{float(value):.{decimals}f}%"


def draw_table(headers, rows, widths, font_size=7.5):
    data = [[Paragraph(str(x), styles["CellHead"]) for x in headers]]
    data.extend([
        [Paragraph(str(x), styles["Cell"]) for x in row]
        for row in rows
    ])
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#B7C2D0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
    ]))
    story.append(table)
    story.append(Spacer(1, 4))


def answer_values(answer):
    return {
        key: float(value)
        for key, value in re.findall(
            r"'([^']+)':\s*(?:np\.float64\()?([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)",
            str(answer),
            flags=re.IGNORECASE,
        )
    }


city_values = city.set_index("city")["net_gmv"].to_dict()
night = segment.loc["Night"]
day = segment.loc["Day"]
answer_rows = []
for row in answers.itertuples(index=False):
    q, question, raw, unit = int(row.question), row.business_question, str(row.answer), row.unit
    values = answer_values(raw)
    if q == 1:
        display = f"{int(raw):,} delivered orders"
    elif q == 2:
        display = "; ".join(
            f"{name} {inr(city_values[name])}" for name in city.sort_values("rank")["city"]
        )
    elif q == 3:
        display = pct(float(raw))
    elif q == 4:
        display = f"Night {inr(values['night'], 2)}/order; day {inr(values['day'], 2)}/order"
    elif q == 5:
        display = f"Night {pct(values['night'])}; day {pct(values['day'])}"
    elif q == 6:
        display = f"Night {inr(night['contribution_per_order'], 2)}/order; day {inr(day['contribution_per_order'], 2)}/order"
    elif q == 7:
        display = raw
    elif q == 8:
        display = pct(float(raw))
    elif q == 9:
        display = f"Night {pct(values['night'])}; day {pct(values['day'])}"
    elif q == 10:
        display = f"{int(raw):,} excess duplicate rows"
    elif q == 11:
        display = f"{int(raw):,} raw rows"
    else:
        result = experiment.loc["night_orders"]
        display = (
            f"Free {float(result['treatment_estimate']):.6f}; "
            f"control {float(result['control_estimate']):.6f} orders/user; "
            f"lift {float(result['relative_lift_pct']):.3f}%"
        )
    answer_rows.append((f"Q{q}", question, display, row.sql_reference))

story.append(Paragraph("Zippto Night Owl — Detailed Analytical Report", styles["ReportTitle"]))
paragraph(
    "Late-night delivery profitability and customer behaviour | Findings are drawn from the final analytical output files.",
    "ReportSubtitle",
)

section("Executive summary")
paragraph(
    f"Do not expand 00:00–03:59 IST operations unchanged. Night contribution is "
    f"<b>{inr(night['contribution_per_order'], 2)}/order</b> versus "
    f"<b>{inr(day['contribution_per_order'], 2)}/order</b> by day. The night segment "
    f"lost <b>{inr(night['contribution'])}</b> after the stated fixed-cost allocation. "
    "Free delivery raised night ordering per assigned user in the experiment window, "
    "but treatment contribution per assigned user was lower. Run a constrained pilot "
    "with a fee or cost intervention and require non-negative night contribution before expansion."
)

section("Population and data-quality reconciliation")
paragraph(
    "The all-period cleaned delivered-order population is 316,981 from 3 Aug 2026 06:00 IST "
    "through 22 Nov 2026 23:59 IST. The dashboard defaults to its Since launch toggle, "
    "filtering from 28 Sep 2026 00:00 IST through that same final timestamp: 173,726 orders. "
    "The difference is 143,255 delivered orders before launch; the two figures use different "
    "date populations, not different cleaning rules."
)
dq_rows = []
for row in data_quality.itertuples(index=False):
    dq_rows.append((row.stage, f"{int(row.rows):,}", row.rule))
draw_table(["Reconciliation stage", "Rows", "Definition"], dq_rows, [48 * mm, 22 * mm, 103 * mm])
paragraph(
    "Counts are audit stages and overlap; they are not intended to sum into one additive waterfall. "
    "Duplicate handling keeps the first order_id. Refunds are separate REFUNDED rows, supported by "
    "negative GMV and linkage to the source ID after removing the -R suffix; sign alone is not used "
    "to classify refunds. UTC Z timestamps convert to Asia/Kolkata, while app timestamps without a "
    "zone are interpreted as IST-local."
)

section("Contribution economics and fixed-cost allocation")
paragraph(
    f"Night delivered orders: {int(night['orders']):,}; day delivered orders: {int(day['orders']):,}. "
    "Net revenue follows the supplied cost sheet (22% × (GMV − discounts) + delivery fees). "
    "Refunds are reported in net-GMV/refund analyses and are not deducted a second time in this "
    "contribution formula."
)
waterfall_rows = [
    (row.component, inr(row.amount), row.calculation)
    for row in waterfall.itertuples(index=False)
]
draw_table(["Waterfall item", "Amount", "Calculation / treatment"], waterfall_rows, [38 * mm, 32 * mm, 103 * mm])
paragraph(
    f"The night fixed-cost calendar is {int(store['enabled_stores'])} enabled stores × "
    f"{int(store['calendar_night_dates'])} inclusive nights = {int(store['store_nights'])} store-nights "
    f"at INR 2,300 each, totaling {inr(store['total_night_store_cost'])}. Its allocation denominator "
    f"is all {int(store['night_orders']):,} delivered night orders ({inr(store['cost_per_night_order'], 2)}/order). "
    f"The calendar contains {int(store['zero_order_store_nights'])} zero-order store-nights; they remain "
    "in the cost base. The Q7 city ranking uses city-specific enabled store-nights and city night orders."
)

section("All 12 business answers")
draw_table(
    ["Q", "Business question", "Final answer", "SQL"],
    answer_rows,
    [10 * mm, 48 * mm, 83 * mm, 32 * mm],
)
paragraph(
    "The answer set is from reports/12_BUSINESS_ANSWERS_FINAL.csv; each record is marked PASS "
    "against its SQL reference. SQL/Python reconciliation outputs are in reports/12_QUESTIONS_VALIDATION.csv "
    "and reports/RECONCILIATION_12.csv."
)

section("Experiment method and results")
paragraph(
    f"Randomized assignment was evaluated at the assigned-user level: "
    f"{int(randomization['assigned_users']):,} total users "
    f"({int(randomization['control_users']):,} control; {int(randomization['free_delivery_users']):,} free delivery), "
    f"with {int(randomization['duplicate_assignments'])} duplicate and "
    f"{int(randomization['missing_assignments'])} missing assignments. Observed city balance p="
    f"{float(randomization['city_chi2_p_value']):.3f}; pre-period order means were "
    f"{float(randomization['pre_period_orders_control_mean']):.3f} and "
    f"{float(randomization['pre_period_orders_free_delivery_mean']):.3f} (Welch p="
    f"{float(randomization['pre_period_orders_welch_p_value']):.3f}). Balance tests do not prove "
    "assignment integrity or rule out unobserved differences."
)

metric_labels = {
    "converted": "Conversion",
    "overall_orders": "All orders per assigned user",
    "night_orders": "Night orders per assigned user",
    "day_orders": "Day orders per assigned user",
    "gmv": "GMV per assigned user",
    "net_revenue": "Net revenue per assigned user",
    "contribution": "Contribution per assigned user",
    "aov": "Average order value",
    "refund_rate_pct": "Refund rate",
}
experiment_rows = []
for key, label in metric_labels.items():
    row = experiment.loc[key]
    experiment_rows.append((
        label,
        f"{float(row['control_estimate']):.4f}",
        f"{float(row['treatment_estimate']):.4f}",
        f"{float(row['absolute_difference']):+.4f}",
        (
            f"{float(row['ci95_low']):+.4f} to {float(row['ci95_high']):+.4f}"
            if pd.notna(row["ci95_low"]) and pd.notna(row["ci95_high"])
            else "Not reported"
        ),
        f"{float(row['p_value']):.3g}",
        f"{float(row['holm_adjusted_p_value']):.3g}",
    ))
draw_table(
    ["Outcome", "Control", "Free", "Difference", "95% CI", "Raw p", "Holm p"],
    experiment_rows,
    [35 * mm, 19 * mm, 19 * mm, 23 * mm, 37 * mm, 18 * mm, 19 * mm],
)
night_result = experiment.loc["night_orders"]
paragraph(
    f"For night orders/user, free delivery was {float(night_result['treatment_estimate']):.6f} versus "
    f"{float(night_result['control_estimate']):.6f} in control (difference "
    f"{float(night_result['absolute_difference']):+.6f}; 95% user-level bootstrap CI "
    f"{float(night_result['ci95_low']):.6f} to {float(night_result['ci95_high']):.6f}; "
    f"raw p={float(night_result['p_value']):.3g}; Holm-adjusted p="
    f"{float(night_result['holm_adjusted_p_value']):.3g}). Holm-Bonferroni covers the nine "
    "reported outcomes. No preregistration evidence is included here, so treat outcomes as exploratory "
    "unless a pre-specified primary metric is independently documented. These estimates concern the "
    "assigned-user experiment window, not long-term retention or future profitability."
)

section("Novelty, dashboard and limitations")
paragraph(
    f"Weekly relative night-order lift moved from {float(novelty.iloc[0]['relative_lift_pct']):.2f}% "
    f"in week 1 to {float(novelty.iloc[-1]['relative_lift_pct']):.2f}% in week 8. The treatment-by-week "
    "interaction is descriptive aggregate evidence, not an independent user-level longitudinal test."
)
paragraph(
    "Dashboard: https://zippto-night-owl-analytics-uqvpvbmg55z2wrpgblyecz.streamlit.app/. "
    "M5 is PARTIAL. The app and selected filters were observed, but all 16 views, every combined-filter "
    "case, empty states, drill-downs and CSV downloads have not all been browser-tested. No dashboard "
    "screenshots are bundled with this report."
)
paragraph(
    "Other limitations: fixed store cost is allocated by calendar/store-night and volume assumptions; "
    "refunds follow the supplied cost-sheet treatment; the observed experiment window is short; weekly "
    "trend results are descriptive; and forecasts/bonus features remain limited. Do not interpret "
    "order-frequency lift by itself as a profitability or durable-retention result."
)

section("AI judgment, reproducibility and source links")
paragraph(
    "AI assisted profiling, drafting and report formatting. The analyst ran the calculations and checked "
    "outputs against SQL/Python results. One genuine limitation found during development was timezone-aware "
    "IST values parsed as UTC without conversion, shifting night-hour classification; it was corrected by "
    "converting explicitly to Asia/Kolkata. See docs/AI_JUDGMENT.md for the documented verification."
)
paragraph(
    "From the repository root, with the supplied data archive and analysis environment locally available, "
    "run: analysis.py; unit_economics.py; store_night_calendar.py; final_answers.py; "
    "validate_12_sql_python.py; experiment_extended.py; novelty_analysis.py; generate_cfo_memo_pdf.py; "
    "generate_detailed_report.py; verify_cfo_pdf.py; then python -m pytest tests -q. Raw source data is "
    "not included in the public Git repository."
)
paragraph(
    "Source: https://github.com/Harika-t634/Zippto-Night-Owl-Analytics | "
    "Dashboard: https://zippto-night-owl-analytics-uqvpvbmg55z2wrpgblyecz.streamlit.app/ | "
    "Public report route: https://harika-t634.github.io/Zippto-Night-Owl-Analytics/ "
    "(route/assets require deployment verification). SQL sources: sql/12_business_answers.sql."
)

doc = SimpleDocTemplate(
    str(OUT),
    pagesize=A4,
    rightMargin=16 * mm,
    leftMargin=16 * mm,
    topMargin=13 * mm,
    bottomMargin=13 * mm,
    title="Zippto Night Owl Detailed Analytical Report",
    author="Zippto Night Owl Analytics",
)
doc.build(story)
PUBLIC_OUT.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(OUT, PUBLIC_OUT)
print(f"Generated {OUT}")
print(f"Synced {PUBLIC_OUT}")
