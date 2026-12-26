import re
from pathlib import Path

import wordninja
from pypdf import PdfReader

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "schemes"

# doc_date: fill "unknown" ones from the first page of each PDF.
# skip_pages: pages to ignore. repair_spacing: fix words glued together by the PDF.
METADATA = {
    "pm_kisan.pdf": {"scheme": "PM-KISAN", "category": "farmer", "doc_date": "2020-03-29"},
    "pmjay.pdf": {"scheme": "Ayushman Bharat PM-JAY", "category": "health", "doc_date": "unknown"},
    "pm_ujjwala.pdf": {"scheme": "PM Ujjwala Yojana", "category": "women", "doc_date": "2023-10-10"},
    "pmay.pdf": {"scheme": "PMAY-Urban 2.0", "category": "housing", "doc_date": "2024-09"},
    "sukanya_samriddhi.pdf": {"scheme": "Sukanya Samriddhi", "category": "women", "doc_date": "2019-12-12"},
    "csss_scholarship.pdf": {"scheme": "Central Sector Scholarship (CSSS)", "category": "education", "doc_date": "2025-26"},
    "aicte_pragati.pdf": {"scheme": "AICTE Pragati Scholarship", "category": "education", "doc_date": "2020", "skip_pages": [2]},
    "aicte_pragati_faq.pdf": {"scheme": "AICTE Pragati Scholarship", "category": "education", "doc_date": "unknown", "repair_spacing": True},
    "post_matric_sc.pdf": {"scheme": "Post Matric Scholarship (SC)", "category": "education", "doc_date": "2021-03"},
    "maha_ebc_scholarship.pdf": {"scheme": "Maharashtra EBC Scholarship", "category": "education", "doc_date": "unknown"},
}

NON_META_KEYS = ("skip_pages", "repair_spacing")


def repair_joined_words(text):
    # Split long letter-runs like "UptoTwoGirlsperfamily" into separate words.
    return re.sub(r"[A-Za-z']{15,}", lambda m: " ".join(wordninja.split(m.group())), text)


def clean_text(text):
    text = re.sub(r"_{3,}", " ", text)       # form blanks
    text = re.sub(r"\.{4,}", " ", text)      # dotted leaders
    text = re.sub(r"[ \t]+", " ", text)      # repeated spaces
    text = re.sub(r"\n{3,}", "\n\n", text)   # extra blank lines
    return text.strip()


def load_pages():
    pages = []
    for pdf_path in sorted(DATA_DIR.glob("*.pdf")):
        meta = METADATA.get(pdf_path.name)
        if meta is None:
            print(f"WARNING: no metadata for {pdf_path.name}, skipping")
            continue
        skip = meta.get("skip_pages", [])
        repair = meta.get("repair_spacing", False)
        extra = {k: v for k, v in meta.items() if k not in NON_META_KEYS}
        reader = PdfReader(str(pdf_path))
        for page_no, page in enumerate(reader.pages, start=1):
            if page_no in skip:
                continue
            raw = page.extract_text() or ""
            if repair:
                raw = repair_joined_words(raw)
            pages.append({
                "text": clean_text(raw),
                "source": pdf_path.name,
                "page": page_no,
                **extra,
            })
    return pages


if __name__ == "__main__":
    pages = load_pages()
    by_file = {}
    for p in pages:
        by_file.setdefault(p["source"], []).append(p)

    for name, items in by_file.items():
        total_chars = sum(len(i["text"]) for i in items)
        empty = sum(1 for i in items if len(i["text"]) < 50)
        avg = total_chars // max(len(items), 1)
        flag = "  <-- CHECK THIS FILE" if avg < 300 or empty > len(items) * 0.3 else ""
        print(f"{name}: {len(items)} pages, {total_chars} chars, avg {avg}/page, {empty} empty pages{flag}")

    print(f"\nTotal pages loaded: {len(pages)}")

    faq = next((p for p in pages if p["source"] == "aicte_pragati_faq.pdf" and p["page"] == 1), None)
    if faq:
        print("\nRepaired FAQ sample:\n", faq["text"][:400].encode("ascii", "ignore").decode())