from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"
OUT = REPORTS / "DETAILED_ANALYTICAL_REPORT.pdf"

segment = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_SEGMENT.csv")
hour = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_HOUR.csv")
hour_band = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_HOUR_BAND.csv")
city = pd.read_csv(REPORTS / "UNIT_ECONOMICS_BY_NIGHT_CITY.csv")
store = pd.read_csv(REPORTS / "STORE_NIGHT_RECONCILIATION.csv").iloc[0]
answers = pd.read_csv(REPORTS / "12_BUSINESS_ANSWERS.csv")
experiment = pd.read_csv(REPORTS / "EXPERIMENT_EXTENDED_RESULTS.csv")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8, leading=10))
styles.add(ParagraphStyle(name="HeadingCustom", parent=styles["Heading1"], textColor=colors.HexColor("#17365D")))

def section(title):
    story.append(Paragraph(title, styles["HeadingCustom"]))
    story.append(Spacer(1, 6))

def table_from_df(frame, columns=None, widths=None):
    frame = frame.copy()
    if columns:
        frame = frame[columns]
    data = [[str(c) for c in frame.columns]] + [[str(v) for v in row] for row in frame.itertuples(index=False, name=None)]
    t = Table(data, repeatRows=1, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#17365D")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),7),
        ("GRID",(0,0),(-1,-1),0.25,colors.grey),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#EEF3F8")]),
    ]))
    story.append(t)
    story.append(Spacer(1,10))

story=[]
section("Zippto Night Owl — Detailed Analytical Report")
story.append(Paragraph("Are Late-Night Orders Making or Losing Money?", styles["Heading2"]))
story.append(Paragraph("Prepared from the supplied 16-week dataset, cleaned delivered-order and refund outputs, cost sheet, experiment assignment and store-night calendar.", styles["Small"]))
story.append(Spacer(1,12))

section("1. Executive conclusion")
story.append(Paragraph(
    "Night delivery was not contribution-positive overall under the supplied cost-sheet assumptions. "
    "Night contribution was negative at approximately ₹21.52 per delivered night order, while day contribution was approximately ₹97.17 per delivered day order.",
    styles["BodyText"]))
story.append(Paragraph(
    "Free delivery increased night orders per assigned user, but the available eight-week period cannot establish a permanent retention or long-term profitability benefit.",
    styles["BodyText"]))

section("2. Data and cleaning basis")
story.append(Paragraph("Raw order rows were 340,249. The pipeline removed 3,702 duplicate excess order-ID rows, excluded 917 test rows, identified 102,224 UTC/raw Z-timestamp rows and retained 10,128 separate negative refund rows. The final cleaned delivered-order output contains 316,981 rows.", styles["Small"]))
story.append(Paragraph("Night means 00:00 to 03:59 inclusive in Asia/Kolkata. The launch cutoff is 28 September 2026 00:00 IST. All Z timestamps are interpreted as UTC and converted to IST; app timestamps are treated as IST-naive.", styles["Small"]))

section("3. Unit economics")
night = segment.set_index("segment").loc["Night"]
day = segment.set_index("segment").loc["Day"]
table_from_df(pd.DataFrame({
    "Segment":["Night","Day"],
    "Orders":[night["orders"],day["orders"]],
    "GMV":[night["gmv"],day["gmv"]],
    "Net revenue":[night["net_revenue"],day["net_revenue"]],
    "Contribution":[night["contribution"],day["contribution"]],
    "Contribution/order":[night["contribution_per_order"],day["contribution_per_order"]],
}))
story.append(Paragraph("Net revenue follows the supplied cost sheet: 22% of (GMV minus discount) plus delivery fee. It does not subtract refunds a second time. Refunds are analyzed separately for net GMV and refund-rate calculations.", styles["Small"]))

section("4. Night store-cost calendar")
table_from_df(pd.DataFrame([{
    "Enabled stores":int(store["enabled_stores"]),
    "Calendar nights":int(store["calendar_night_dates"]),
    "Store-nights":int(store["store_nights"]),
    "Zero-order store-nights":int(store["zero_order_store_nights"]),
    "Night orders":int(store["night_orders"]),
    "Total fixed cost":store["total_night_store_cost"],
}]), widths=[70]*6)
story.append(Paragraph("The fixed-cost period contains 56 inclusive calendar nights from 28 September through 22 November 2026. Sixteen enabled stores create 896 store-nights at ₹2,300 each, totaling ₹2,060,800. The allocation denominator is 29,343 delivered night orders, giving ₹70.2314 of fixed cost per night order in the overall model.", styles["Small"]))

section("5. Profitability by city")
table_from_df(city, columns=["city","orders","gmv","net_revenue","contribution","contribution_per_order"], widths=[70,55,75,75,75,75])
story.append(Paragraph("City night contribution is calculated after applying that city's enabled-store-night fixed cost over that city's night orders. Hyderabad is the lowest result at approximately -₹52.14 per night order.", styles["Small"]))

section("6. Hour-band profitability")
table_from_df(hour_band, columns=["hour_band","orders","net_revenue","allocated_night_store_cost","contribution","contribution_per_order"], widths=[65,55,75,75,75,75])

section("7. Twelve business questions")
table_from_df(answers, columns=["question","metric","answer","query_reference"], widths=[35,185,210,90])

section("8. Experiment findings")
table_from_df(experiment, columns=["metric","control_estimate","treatment_estimate","absolute_difference","relative_lift_pct","ci95_low","ci95_high","p_value","control_n","treatment_n"], widths=[55,58,58,58,55,58,58,48,50,50])
story.append(Paragraph("Primary observed result: night orders per assigned user were 0.746706 for free delivery versus 0.650129 for control, a 14.855% relative lift. The user-level bootstrap 95% interval was 0.064658 to 0.125838. Conversion and net-revenue differences were not practically strong or consistently significant; contribution per assigned user was lower for free delivery in the current cost treatment.", styles["Small"]))

section("9. Novelty and limitations")
story.append(Paragraph("Weekly relative night-order lift was 36.57% in the first week and fell to -0.03% in week 8. The treatment-by-week coefficient was negative and aggregate weekly interaction is descriptive, not a confirmatory user-level longitudinal test.", styles["Small"]))
story.append(Paragraph("Limitations include the short eight-week window, potential customer mix changes, fixed-cost allocation assumptions, missing information on long-run retention, and the inability to observe post-period incremental lifetime behavior.", styles["Small"]))

section("10. CFO recommendation")
story.append(Paragraph("Do not expand all-night operations unchanged. Restrict operations to a measured 4-week pilot in viable city/store/hour combinations, test a delivery-fee floor or cost operating model, and require at least ₹0 contribution per night order before broader expansion.", styles["Small"]))
story.append(Paragraph("Track night contribution per order, free/control night order frequency, net revenue per assigned user, refund rate and weekly novelty. Stop or contract clearly negative combinations after two review cycles.", styles["Small"]))

section("11. Reproducibility")
story.append(Paragraph("Core scripts: analysis.py, unit_economics.py, store_night_calendar.py, final_answers.py, validate_12_sql_python.py, experiment_extended.py and novelty_analysis.py. Validation suite: pytest -q.", styles["Small"]))

doc=SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
doc.build(story)
print(OUT)
