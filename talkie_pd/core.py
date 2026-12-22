"""Rights-gated corpus primitives."""
from __future__ import annotations
import hashlib, json, re, unicodedata
from dataclasses import asdict, dataclass, field
from difflib import SequenceMatcher
from enum import Enum
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

class RightsStatus(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"

@dataclass
class RightsRecord:
    status: RightsStatus = RightsStatus.INSUFFICIENT_EVIDENCE
    jurisdiction: str | None = None
    determination: str | None = None
    evidence: list[str] = field(default_factory=list)
    hosting_terms: str | None = None
    redistribution: str | None = None
    commercial_use: str | None = None
    verified_at: str | None = None
    method: str | None = None
    reviewer: str | None = None

    def export_eligible(self) -> bool:
        return self.status is RightsStatus.APPROVED and all((
            self.jurisdiction, self.determination, self.evidence,
            self.hosting_terms, self.redistribution, self.verified_at,
            self.method, self.reviewer))

@dataclass
class Document:
    document_id: str
    title: str
    author: str | None
    publication_date: str | None
    source_id: str
    source_url: str
    original_language: str = "eng"
    edition: str | None = None
    publisher: str | None = None
    publication_location: str | None = None
    subject: list[str] = field(default_factory=list)
    genre: list[str] = field(default_factory=list)
    historical_period: str | None = None
    raw_sha256: str | None = None
    text_sha256: str | None = None
    text: str = ""
    rights: RightsRecord = field(default_factory=RightsRecord)
    quality: dict[str, Any] = field(default_factory=dict)
    processing_history: list[dict[str, Any]] = field(default_factory=list)
    deduplication: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", self.document_id):
            raise ValueError("invalid document_id")
        if not self.title.strip() or not self.source_id.strip() or not self.source_url.strip():
            raise ValueError("title, source_id, and source_url are required")
        if self.publication_date and not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", self.publication_date):
            raise ValueError("publication_date must be YYYY, YYYY-MM, or YYYY-MM-DD")

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def stable_document_id(source_id: str, resource_id: str) -> str:
    return hashlib.sha256(f"{source_id.strip().lower()}:{resource_id.strip()}".encode()).hexdigest()[:24]

def safe_relative_path(name: str) -> Path:
    if not isinstance(name, str) or not name or "\x00" in name or "\\" in name:
        raise ValueError("unsafe path")
    pure = PurePosixPath(name)
    if pure.is_absolute() or any(p in ("", ".", "..") for p in pure.parts) or ":" in pure.parts[0]:
        raise ValueError("unsafe path")
    return Path(*pure.parts)

def normalize_historical_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))
    lines = [re.sub(r"[\t\f\v ]+", " ", line).strip() for line in text.split("\n")]
    result = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    return result + ("\n" if text else "")

def assess_ocr(text: str) -> dict[str, Any]:
    tokens = re.findall(r"\S+", text)
    replacement = text.count("\ufffd")
    controls = sum(ord(c) < 32 and c not in "\n\r\t" for c in text)
    suspicious = sum(bool(re.search(r"[|]{2,}|[_]{3,}|[~]{3,}", token)) for token in tokens)
    lines = text.splitlines()
    repeated = len(lines) - len(set(lines)) if lines else 0
    status = "REVIEW_REQUIRED" if replacement or controls or (tokens and suspicious / len(tokens) > .08) else "ASSESSED"
    return {"characters": len(text), "tokens": len(tokens), "replacement_character_count": replacement,
            "control_character_count": controls, "suspicious_token_count": suspicious,
            "repeated_line_count": repeated, "status": status}

def duplicate_candidates(documents: Iterable[Document], threshold: float = .94) -> list[dict[str, Any]]:
    docs, found = list(documents), []
    for i, a in enumerate(docs):
        for b in docs[i+1:]:
            if a.raw_sha256 and a.raw_sha256 == b.raw_sha256:
                method, score = "exact_file_sha256", 1.0
            elif a.text and b.text and normalize_historical_text(a.text) == normalize_historical_text(b.text):
                method, score = "exact_normalized_text", 1.0
            elif a.text and b.text:
                method = "near_duplicate_sequence_matcher"
                score = SequenceMatcher(None, normalize_historical_text(a.text),
                                         normalize_historical_text(b.text), autojunk=False).ratio()
            else:
                continue
            if score >= threshold:
                found.append({"candidate_ids": [a.document_id, b.document_id], "method": method,
                    "similarity": round(score, 6), "decision": "REVIEW_REQUIRED",
                    "reason": "Similarity is a review signal; editions are never merged automatically.",
                    "source_references": [a.source_url, b.source_url]})
    return found

def build_manifest(documents: Iterable[Document], dataset_id: str, version: str,
                   pipeline_version: str, export_config: dict | None = None,
                   tool_versions: dict | None = None) -> dict:
    entries = []
    for doc in sorted(documents, key=lambda d: d.document_id):
        doc.validate()
        entries.append({"document_id": doc.document_id, "source_id": doc.source_id,
            "source_url": doc.source_url, "raw_sha256": doc.raw_sha256,
            "text_sha256": doc.text_sha256 or sha256_bytes(doc.text.encode()),
            "rights_status": doc.rights.status.value, "quality_status": doc.quality.get("status", "NOT_ASSESSED"),
            "deduplication_status": doc.deduplication.get("decision", "NOT_REVIEWED"),
            "exclusion_reason": None if doc.rights.export_eligible() else "rights_not_approved_or_evidence_incomplete"})
    return {"dataset_id": dataset_id, "dataset_version": version, "pipeline_version": pipeline_version,
            "documents": entries, "export_config": export_config or {}, "tool_versions": tool_versions or {}}

def manifest_bytes(manifest: dict) -> bytes:
    return (json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()

def export_jsonl(documents: Iterable[Document], destination: Path, high_quality_only: bool = False,
                 periods: set[str] | None = None, subjects: set[str] | None = None,
                 sources: set[str] | None = None) -> int:
    rows = []
    for doc in sorted(documents, key=lambda d: d.document_id):
        doc.validate()
        if not doc.rights.export_eligible(): continue
        if high_quality_only and doc.quality.get("status") != "ASSESSED": continue
        if periods and doc.historical_period not in periods: continue
        if subjects and not subjects.intersection(doc.subject): continue
        if sources and doc.source_id not in sources: continue
        rows.append({"document_id": doc.document_id, "text": doc.text, "title": doc.title,
            "author": doc.author, "publication_date": doc.publication_date, "source_id": doc.source_id,
            "source_url": doc.source_url, "rights": asdict(doc.rights),
            "processing_history": doc.processing_history, "quality": doc.quality,
            "edition": doc.edition, "publisher": doc.publisher,
            "publication_location": doc.publication_location, "language": doc.original_language,
            "subjects": doc.subject, "genres": doc.genre})
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_name(destination.name + ".tmp")
    temp.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")
    temp.replace(destination)
    return len(rows)
