import argparse
import json
from collections import Counter
from pathlib import Path
from pypdf import PdfReader


def main():
    parser = argparse.ArgumentParser(description="Explore and validate the NCERT Biology dataset.")
    parser.add_argument("--data-dir", required=True, help="Directory containing NCERT PDFs")
    parser.add_argument("--manifest", default="data/manifest.json", help="Path to manifest.json")
    parser.add_argument("--pages", default="data/pages.jsonl", help="Path to pages.jsonl")
    parser.add_argument("--lookup-page-id", action="append", default=[], help="Page ID(s) to inspect")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    if not data_dir.exists():
        print(f"[ERROR] Data directory not found: {data_dir}")
        return

    pdfs = sorted(data_dir.rglob("*.pdf"))
    if not pdfs:
        print(f"[WARNING] No PDF files found in {data_dir} (0 PDFs, 0 pages).")
        return

    class_pdfs = Counter()
    class_pages = Counter()
    for pdf in pdfs:
        cls = "Class 11" if "11" in str(pdf) else ("Class 12" if "12" in str(pdf) else pdf.parent.name)
        pages = len(PdfReader(str(pdf)).pages)
        class_pdfs[cls] += 1
        class_pages[cls] += pages

    print(f"Total PDFs: {len(pdfs)} | Total Pages: {sum(class_pages.values())}")
    for cls in sorted(class_pdfs):
        print(f"  - {cls}: {class_pdfs[cls]} PDFs, {class_pages[cls]} pages")

    pages_path = Path(args.pages)
    if pages_path.exists():
        records = [json.loads(line) for line in pages_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        page_map = {r["page_id"]: r for r in records if "page_id" in r}
        print(f"Loaded {len(records)} records | Unique Page IDs: {len(page_map)}")

        for pid in args.lookup_page_id:
            rec = page_map.get(pid)
            print(f"\n--- Sample Page Lookup: {pid} ---")
            if rec:
                print(json.dumps(rec, indent=2)[:600])
            else:
                print("Page ID not found in pages.jsonl")


if __name__ == "__main__":
    main()
