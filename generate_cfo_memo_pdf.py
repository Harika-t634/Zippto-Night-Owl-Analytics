from pathlib import Path
import re
import shutil

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph

base = Path(__file__).resolve().parent
text = (base / "reports" / "CFO_MEMO.md").read_text(encoding="utf-8")
out = base / "reports" / "CFO_MEMO.pdf"
public_out = base / "docs" / "reports" / "CFO_MEMO.pdf"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="MemoTitle", parent=styles["Title"], fontSize=16, leading=18, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="MemoSection", parent=styles["Heading2"], fontSize=10.5, leading=12,
    spaceBefore=4, spaceAfter=2,
))
styles.add(ParagraphStyle(
    name="MemoBody", parent=styles["BodyText"], fontSize=8.2, leading=9.6,
    spaceAfter=3,
))
story = []
for raw_line in text.splitlines():
    line = raw_line.strip()
    if not line:
        continue
    if line.startswith("# "):
        story.append(Paragraph(line[2:], styles["MemoTitle"]))
    elif line.startswith("## "):
        story.append(Paragraph(line[3:], styles["MemoSection"]))
    else:
        line = line.replace("\u20b9", "INR ")
        line = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", line)
        line = re.sub(r"^(\d+)\.\s+", r"<b>\1.</b> ", line)
        story.append(Paragraph(line, styles["MemoBody"]))
SimpleDocTemplate(
    str(out), pagesize=letter, rightMargin=42, leftMargin=42, topMargin=38, bottomMargin=38,
    title="Zippto Night Owl CFO Decision Memo", author="Zippto Night Owl Analytics",
).build(story)
public_out.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(out, public_out)
print(out)
print(public_out)
