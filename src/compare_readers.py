from pathlib import Path
from pypdf import PdfReader
import fitz  # PyMuPDF

pdf = Path(__file__).resolve().parent.parent / "data" / "schemes" / "aicte_pragati_faq.pdf"

old = PdfReader(str(pdf)).pages[0].extract_text() or ""
new = fitz.open(str(pdf))[0].get_text()

print("=== pypdf ===")
print(old[:500].encode("ascii", "ignore").decode())
print("\n=== PyMuPDF ===")
print(new[:500].encode("ascii", "ignore").decode())