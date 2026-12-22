import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from talkie_pd.core import Document, RightsRecord, RightsStatus, assess_ocr, build_manifest, duplicate_candidates, export_jsonl, manifest_bytes, normalize_historical_text, safe_relative_path, sha256_bytes, stable_document_id
from talkie_pd.pipeline import extract_zip_safely, ingest_local_text

def approved():
    return RightsRecord(status=RightsStatus.APPROVED, jurisdiction="US",
        determination="Individually reviewed work and edition", evidence=["https://example.org/evidence"],
        hosting_terms="Item terms reviewed", redistribution="PERMITTED", commercial_use="REVIEWED",
        verified_at="2026-12-22", method="manual review", reviewer="fixture-reviewer")

def document(identifier="doc-1", text="The colour of the sky.", rights=None):
    return Document(identifier, "Historical Work", "A. Author", "1901", "fixture",
        "https://example.org/item", text=text, rights=rights or RightsRecord())

class CoreTests(unittest.TestCase):
    def test_spelling_preserved(self):
        self.assertEqual(normalize_historical_text(" The colour  \n\n\n of honour. "), "The colour\n\n of honour.\n")
    def test_corrupt_encoding_flagged(self):
        self.assertEqual(assess_ocr("bad \ufffd text")["status"], "REVIEW_REQUIRED")
    def test_stable_id(self):
        self.assertEqual(stable_document_id("PG", "123"), stable_document_id("pg", "123"))
    def test_path_traversal(self):
        for name in ("../secret", "/etc/passwd", "C:/temp/x", "a\\..\\b"):
            with self.assertRaises(ValueError):
                safe_relative_path(name)
    def test_duplicate_is_review_not_merge(self):
        matches = duplicate_candidates([document("a"), document("b")])
        self.assertEqual(matches[0]["decision"], "REVIEW_REQUIRED")
        self.assertEqual(matches[0]["candidate_ids"], ["a", "b"])
    def test_manifest_is_deterministic(self):
        a = build_manifest([document()], "fixture", "1", "0.1")
        b = build_manifest([document()], "fixture", "1", "0.1")
        self.assertEqual(manifest_bytes(a), manifest_bytes(b))
    def test_export_requires_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.jsonl"
            self.assertEqual(export_jsonl([document()], path), 0)
            self.assertEqual(path.read_text(), "")
            self.assertEqual(export_jsonl([document(rights=approved())], path), 1)
            self.assertEqual(json.loads(path.read_text())["rights"]["status"], "APPROVED")
    def test_ingestion_hashes_and_preserves_spelling(self):
        raw = b"The colour of\r\nhonour."
        result = ingest_local_text(document(), raw)
        self.assertEqual(result.raw_sha256, sha256_bytes(raw))
        self.assertIn("colour", result.text)
        self.assertEqual(result.quality["status"], "ASSESSED")
    def test_zip_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "bad.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("../escape.txt", "bad")
            with self.assertRaises(ValueError):
                extract_zip_safely(archive, Path(tmp) / "out")

if __name__ == "__main__":
    unittest.main()
