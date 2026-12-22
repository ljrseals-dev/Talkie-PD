"""Offline CLI; reports text quality but never grants rights approval."""
import argparse
import json
from pathlib import Path
from .core import assess_ocr, normalize_historical_text, sha256_bytes

def main() -> int:
    parser = argparse.ArgumentParser(prog="talkie-pd")
    sub = parser.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect-text", help="assess a local UTF-8 text file")
    inspect.add_argument("path", type=Path)
    inspect.add_argument("--dry-run", action="store_true", help="report only; no output files are written")
    args = parser.parse_args()
    raw = args.path.read_bytes()
    text = normalize_historical_text(raw.decode("utf-8", errors="replace"))
    report = {"input": args.path.name, "raw_sha256": sha256_bytes(raw),
        "normalized_sha256": sha256_bytes(text.encode()), "quality": assess_ocr(text),
        "rights_status": "INSUFFICIENT_EVIDENCE"}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
