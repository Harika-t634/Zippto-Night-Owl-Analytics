from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

base = Path(__file__).resolve().parent
text = (base / "reports" / "CFO_MEMO.md").read_text()
out = base / "reports" / "CFO_MEMO.pdf"

styles = getSampleStyleSheet()
story = []
for block in text.split("\n\n"):
    block = block.strip()
    if not block:
        continue
    if block.startswith("#"):
        title = block.lstrip("# ").split("\n", 1)[0]
        story.append(Paragraph(title, styles["Title"]))
    else:
        for line in block.split("\n"):
            if line.startswith("##"):
                story.append(Spacer(1, 8))
                story.append(Paragraph(line.lstrip("# "), styles["Heading2"]))
            elif line:
                story.append(Paragraph(line, styles["BodyText"]))
SimpleDocTemplate(str(out), pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54).build(story)
print(out)
