#!/usr/bin/env python3
"""
Skeleton for filtering a streamed public-domain book dataset by year / language.
Adapt the field names to the actual schema of the dataset you load.
"""

from datasets import load_dataset  # requires: pip install datasets

def main():
    # Example only – replace with real field names after inspecting one row
    ds = load_dataset(
        "institutional/institutional-books-1.0",
        split="train",
        streaming=True
    )

    count = 0
    for row in ds:
        # Inspect once:
        # print(row.keys())
        # break

        year = row.get("year") or row.get("date") or row.get("publication_year")
        lang = (row.get("language") or row.get("lang") or "").lower()

        if year is not None and int(year) <= 1930 and "en" in lang:
            # process or save the OCR text field
            text = row.get("text") or row.get("ocr_text") or row.get("content")
            if text:
                count += 1
                if count <= 3:
                    print("--- sample ---")
                    print("Year:", year, "Lang:", lang)
                    print(str(text)[:400], "...")
                if count >= 10:
                    break

    print(f"Found {count} matching rows (demo limit).")

if __name__ == "__main__":
    main()
