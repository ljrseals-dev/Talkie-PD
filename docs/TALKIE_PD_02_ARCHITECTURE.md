# TALKIE-PD-02 Architecture

## Scope

Talkie-PD prepares individually selected historical texts. It is not the Talkie training corpus and does not train models. 5-Senses-Training and the separate 5-Senses framework are outside this repository's dependency graph.

## Processing model

1. Discover candidate metadata through a source adapter.
2. Inspect source terms and individual-item rights independently.
3. Preserve acquired bytes and their SHA-256 digest.
4. Decode, structurally normalize and assess a working text copy.
5. Review quality and duplicate candidates; never merge editions automatically.
6. Approve rights only with jurisdiction, determination, evidence, hosting terms, redistribution decision, date, method and reviewer.
7. Export only fully evidenced APPROVED records.

talkie_pd.core contains data models, stable identifiers, text normalization, OCR heuristics, duplicate candidate reporting, canonical manifests and JSONL export. talkie_pd.pipeline contains offline ingestion and guarded ZIP extraction. talkie_pd.sources defines source adapter contracts and conservative source adapters.

## Source adapters

Adapter identifiers cover Project Gutenberg, Internet Archive, Institutional Books 1.0 and Common Pile. These initial adapters intentionally do not claim API discovery or download eligibility: source-specific catalog implementations and current terms review are required before retrieval. The common adapter denies retrieval by default.

## Rights governance

The rights record separates the underlying work's copyright determination from hosting terms and redistribution permissions. APPROVED alone is insufficient: the exporter additionally requires evidence fields and reviewer metadata. A pre-1931 date is not a legal determination. Modern editions, translations, scans, OCR layers and dataset agreements may carry separate rights or restrictions. Commercial-use permission is recorded separately and must not be inferred.

## OCR and normalization

Raw bytes are hashed; processing does not overwrite a source file. Default normalization performs Unicode NFC and structural whitespace cleanup only. It does not modernize spelling, grammar or punctuation. OCR reports use transparent heuristics, not page-level verification or source-engine confidence.

## Deduplication

Exact raw hashes, normalized text equality and near-text similarity are reported. Similarity creates a review candidate, not automatic deletion or merge. Edition identity and provenance remain with each record.

## Manifests and exports

Manifest serialization uses sorted keys and stable document ordering. Variable creation timestamps are omitted from canonical manifest bytes; a caller may store timestamps in a separate run envelope. JSONL export filters rights first and preserves identifiers, text, metadata, rights and processing history. An export is not legal clearance beyond its supplied records.

## Security

ZIP extraction rejects traversal, absolute and drive-like paths, symlinks, excessive member counts and excessive uncompressed size. Inputs are untrusted bytes and are never executed. Network acquisition is not enabled by the initial adapters. Production downloaders must add allowlisted hosts, timeouts, byte limits, content-type checks and terms review before use.

## Dry-run

    python -m talkie_pd.cli inspect-text samples/elementary_science_excerpt.txt --dry-run

The command reports hashes and heuristic quality only. It does not download, approve rights or create training exports.

## Testing

Run: python -m unittest discover -s tests -v. Tests use local fixtures and no unrestricted network access.

## Known limitations

- Source discovery and network retrieval are adapter contracts, not completed live integrations.
- No external rights database or legal opinion is consulted.
- OCR assessment is heuristic and no OCR engine is bundled.
- Near-duplicate similarity is a review aid and may be expensive for large corpora.
- Parquet is omitted to avoid an unjustified dependency.
- No corpus is bundled or claimed complete, licensed for commercial training, or historically validated.
