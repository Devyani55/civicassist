from pathlib import Path
from pypdf import PdfReader

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "schemes"

for pdf in sorted(DATA_DIR.glob("*.pdf")):
    text = " ".join((p.extract_text() or "") for p in PdfReader(str(pdf)).pages)
    tokens = [t for t in text.split() if not any(c in t for c in "/@:")]  # ignore URLs and emails
    long_tokens = [t for t in tokens if len(t) > 20]
    pct = 100 * len(long_tokens) / max(len(tokens), 1)
    print(f"{pdf.name}: {len(tokens)} tokens, {len(long_tokens)} over 20 chars ({pct:.1f}%)")
    for t in long_tokens[:3]:
        print("    e.g.", t.encode("ascii", "ignore").decode()[:60])
        