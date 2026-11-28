#!/usr/bin/env python3
"""Print the key public-domain historical text sources useful for Talkie-style work."""

print("""
=== Primary high-quality OCR / public-domain book collections ===

1. Institutional Books 1.0 (largest single refined collection)
   HF: https://huggingface.co/datasets/institutional/institutional-books-1.0
   Paper: https://arxiv.org/abs/2506.08300
   ~983k volumes, ~242B tokens, original + post-processed OCR

2. Common Pile subsets
   pre_1929_books : https://huggingface.co/datasets/common-pile/pre_1929_books
   library_of_congress : https://huggingface.co/datasets/common-pile/library_of_congress
   (also see the full Common Pile v0.1 collection)

3. Project Gutenberg
   https://www.gutenberg.org/
   High-quality plain-text editions of many pre-1931 works

4. Internet Archive
   https://archive.org/
   Search with year filters ≤ 1930; many volumes include OCR text layers

Talkie itself credits the Institutional Data Initiative, Internet Archive, and Common Pile efforts.

Streaming example (Institutional Books):
  from datasets import load_dataset
  ds = load_dataset("institutional/institutional-books-1.0", split="train", streaming=True)
""")
