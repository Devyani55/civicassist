import sys
from pathlib import Path
from pypdf import PdfReader

name = sys.argv[1]
pdf = Path(__file__).resolve().parent.parent / "data" / "schemes" / name
reader = PdfReader(str(pdf))
print(f"{name}: {len(reader.pages)} pages")
for i, page in enumerate(reader.pages, start=1):
    print(f"\n--- page {i} ---")
    print((page.extract_text() or "")[:1500].encode("ascii", "ignore").decode())