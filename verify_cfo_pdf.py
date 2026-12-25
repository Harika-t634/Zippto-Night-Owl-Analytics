from pathlib import Path
import re

base = Path(__file__).resolve().parent
pdf = base / "reports" / "CFO_MEMO.pdf"
data = pdf.read_bytes()

counts = [int(x) for x in re.findall(rb"/Count\s+(\d+)", data)]
page_tokens = len(re.findall(rb"/Type\s*/Page\b", data))
print({"pdf_bytes": len(data), "page_tree_counts": counts, "page_tokens": page_tokens})

memo = (base / "reports" / "CFO_MEMO.md").read_text()
required = [
    "Executive decision",
    "Three strongest evidence points",
    "Financial implications",
    "Risks and uncertainties",
    "Recommended next action",
]
print({"required_memo_sections_present": all(x in memo for x in required)})
