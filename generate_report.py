from pathlib import Path
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

base = Path(__file__).resolve().parent
answers = pd.read_csv(base / "reports" / "12_BUSINESS_ANSWERS.csv")
out = base / "reports" / "CFO_REPORT.pdf"

c = canvas.Canvas(str(out), pagesize=letter)
width, height = letter
c.setFont("Helvetica-Bold", 16)
c.drawString(50, height-50, "Zippto Night Owl - CFO Report")
c.setFont("Helvetica", 10)
c.drawString(50, height-70, "Prepared from cleaned dataset; figures reflect documented assumptions.")
y = height-100
for _, r in answers.iterrows():
    text = f"{r['question']}. {r['metric']}: {r['answer']}"
    c.setFont("Helvetica-Bold", 9)
    c.drawString(50, y, text[:110])
    y -= 24
    if y < 60:
        c.showPage()
        y = height-50
c.save()
print(out)
