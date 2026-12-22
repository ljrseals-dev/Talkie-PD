"""Offline-first ingestion helpers and guarded archive extraction."""
from pathlib import Path
import zipfile
from .core import Document, assess_ocr, normalize_historical_text, safe_relative_path, sha256_bytes

def ingest_local_text(document: Document, raw: bytes, encoding: str = "utf-8") -> Document:
    document.raw_sha256 = sha256_bytes(raw)
    decoded = raw.decode(encoding, errors="replace")
    document.text = normalize_historical_text(decoded)
    document.text_sha256 = sha256_bytes(document.text.encode("utf-8"))
    document.quality = assess_ocr(document.text)
    document.processing_history.append({
        "stage": "decode_normalize_assess", "encoding": encoding,
        "normalization": "NFC and structural whitespace only; historical language preserved",
        "raw_sha256": document.raw_sha256, "output_sha256": document.text_sha256})
    return document

def extract_zip_safely(archive: Path, destination: Path, max_members: int = 1000,
                       max_uncompressed_bytes: int = 100_000_000) -> list[Path]:
    extracted = []
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        infos = zf.infolist()
        if len(infos) > max_members: raise ValueError("archive member limit exceeded")
        if sum(i.file_size for i in infos) > max_uncompressed_bytes:
            raise ValueError("archive uncompressed size limit exceeded")
        root = destination.resolve()
        for info in infos:
            name = info.filename.rstrip("/")
            if not name: continue
            relative = safe_relative_path(name)
            mode = info.external_attr >> 16
            if mode and (mode & 0o170000) == 0o120000: raise ValueError("archive symlinks are not allowed")
            target = destination / relative
            if root not in target.resolve().parents: raise ValueError("archive path escapes destination")
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            data = zf.read(info)
            if len(data) != info.file_size: raise ValueError("archive member size mismatch")
            target.write_bytes(data)
            extracted.append(target)
    return extracted
