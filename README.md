# Talkie-Style Public-Domain Historical Text Starter Kit

**Purpose**: Practical starting point for working with the kinds of pre-1931 English public-domain texts (books, textbooks, reference works, OCR’d scans) that underpin vintage language models such as talkie-1930-13b.

This is **not** the full Talkie training corpus (that is hundreds of billions of tokens and is not released as a single archive).  
It is a documented, legal, ready-to-use entry point so you can begin building or augmenting a local knowledge archive (e.g. for ljrseals-dev/5-Senses).

## Why “what happened”

You asked for a zip of “all the solid documents and texts and textbooks… the OCR”.  
The real sources are multi-terabyte collections already published by libraries and research groups.  
I cannot (and should not) mirror the entire multi-hundred-GB / multi-TB sets here.  
Instead this kit gives you:

1. Exact links and commands to the **primary high-quality OCR corpora**
2. License / provenance notes
3. A few clean, short, confirmed public-domain sample texts
4. Simple helper scripts
5. Guidance on integrating into a classical / local-first system

## Primary Sources (the real “solid” OCR’d collections)

### 1. Institutional Books 1.0 (recommended first stop)
- ~983,000 public-domain volumes
- ~242 billion tokens
- Original Google-Books OCR + post-processed OCR
- Rich bibliographic + generated metadata
- Hugging Face: https://huggingface.co/datasets/institutional/institutional-books-1.0
- Paper: https://arxiv.org/abs/2506.08300
- Terms: check the dataset card (early-access terms apply)

Streaming example (Python):
```python
from datasets import load_dataset
ds = load_dataset("institutional/institutional-books-1.0", split="train", streaming=True)
for row in ds:
    print(row.get("title_src"), row.get("year"))
    # row contains OCR text fields
    break
```

### 2. Common Pile book subsets
- pre_1929_books: https://huggingface.co/datasets/common-pile/pre_1929_books
- library_of_congress: https://huggingface.co/datasets/common-pile/library_of_congress
- project_gutenberg subset also available in the Common Pile collection

### 3. Internet Archive + Project Gutenberg
- Search archive.org with year filters ≤ 1930
- Project Gutenberg (plain text, high quality): https://www.gutenberg.org/
- Many individual volumes already have clean text + OCR layers

Talkie’s own description credits the Institutional Data Initiative, Internet Archive, and Common Pile efforts.

## OCR Reality Check (from the Talkie report)
Standard OCR on historical scans is noisy.  
Talkie measured ~30 % learning efficiency vs human transcription; simple regex cleaning recovered a good portion.  
They are developing a dedicated “vintage OCR” pipeline.  
Expect to clean or re-OCR if you care about maximum quality.

## Sample texts included in this kit
Short, confirmed public-domain works (US copyright expired) placed in `samples/`:
- A classic etiquette / letter-writing style reference excerpt
- A short scientific / educational text
- A public-domain encyclopedia-style entry

These are illustrative only. Use the large collections above for real scale.

## Helper scripts
See `scripts/`:
- `list_sources.py` – prints the key download / streaming commands
- `simple_filter_example.py` – skeleton for year / language filtering once you have a local shard

## Integrating with 5-Senses / classical AI laboratory
1. Keep your Hopfield / expert-system / BM25 core authoritative.
2. Ingest selected volumes or passages into the BM25 archive with explicit provenance tags:
   - source = “Institutional Books 1.0 / Internet Archive / Gutenberg”
   - year ≤ 1930
   - truth-status = OFFICIAL (for the historical text itself) or PLAUSIBLE/SPECULATIVE when used for modern reasoning
3. Optionally route selected queries to a local talkie-1930-13b instance as a “second brain” that has never seen the modern web.
4. Never let the LLM overwrite your classical truth-status discipline.

## License reminder
All material pointed to here is public domain in the United States for works published before 1931 (or earlier).  
Always verify the specific volume’s status and any additional terms on the hosting platform (especially Institutional Books early-access terms).  
This starter kit itself is released under CC0 / public domain dedication for the documentation and sample scaffolding.

## TALKIE-PD-02 Corpus Engineering\n\nThe repository now includes an offline-first Python foundation in `talkie_pd/` for rights-gated records, structural text normalization, OCR heuristics, duplicate review candidates, canonical manifests, JSONL exports, and guarded ZIP extraction. Source adapter contracts identify Project Gutenberg, Internet Archive, Institutional Books 1.0, and Common Pile; live catalog discovery and retrieval remain unimplemented and retrieval is denied by default until item-specific rights and terms are verified.\n\nSee `docs/TALKIE_PD_02_ARCHITECTURE.md` for architecture, dry-run usage, security boundaries, testing, and known limitations. Run `python -m unittest discover -s tests -v` for local tests. Inspect a sample without downloading a corpus with `python -m talkie_pd.cli inspect-text samples/elementary_science_excerpt.txt --dry-run`.\n\nTalkie-PD is separate from `5-Senses-Training` and the `5-Senses` framework; neither is a dependency.\n\n## Next steps you can request
- More sample texts of a particular genre (etiquette manuals, scientific textbooks, encyclopedias, case law, etc.)
- A minimal BM25 ingestion script tailored to 5-Senses
- Quantization / local inference notes for talkie-1930 itself
- Filtering recipes for English-only, science, or reference works

Created for use with the Talkie vintage LM research and local-first classical AI systems.
