from pathlib import Path
import re

p = Path(__file__).resolve().parent/"reports"/"DETAILED_ANALYTICAL_REPORT.pdf"
b = p.read_bytes()
print({
    "bytes":len(b),
    "page_tokens":len(re.findall(rb"/Type\s*/Page\b",b)),
    "page_counts":[int(x) for x in re.findall(rb"/Count\s+([0-9]+)",b)],
})
