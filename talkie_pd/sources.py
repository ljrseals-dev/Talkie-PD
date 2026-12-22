"""Conservative source adapter contracts; retrieval denied until terms are reviewed."""
from dataclasses import dataclass, field
from typing import Any, Protocol
from urllib.parse import urlparse

@dataclass
class SourceCandidate:
    source_id: str
    resource_id: str
    title: str
    url: str
    metadata: dict[str, Any] = field(default_factory=dict)
    rights_evidence: list[str] = field(default_factory=list)
    hosting_terms_url: str | None = None

class SourceAdapter(Protocol):
    source_id: str
    def discover(self, query: str, limit: int = 10) -> list[SourceCandidate]: ...
    def metadata(self, resource_id: str) -> SourceCandidate: ...
    def inspect_terms(self) -> dict[str, str]: ...
    def retrieval_eligibility(self, candidate: SourceCandidate) -> tuple[bool, str]: ...

class CatalogAdapter:
    source_id = "abstract"
    terms_url = ""
    def discover(self, query: str, limit: int = 10) -> list[SourceCandidate]:
        if not 1 <= limit <= 100: raise ValueError("limit must be between 1 and 100")
        raise NotImplementedError("source-specific catalog discovery is not configured")
    def metadata(self, resource_id: str) -> SourceCandidate:
        raise NotImplementedError("source-specific metadata lookup is not configured")
    def inspect_terms(self) -> dict[str, str]:
        return {"terms_url": self.terms_url, "status": "REVIEW_REQUIRED"}
    def retrieval_eligibility(self, candidate: SourceCandidate) -> tuple[bool, str]:
        parsed = urlparse(candidate.url)
        if parsed.scheme != "https" or not parsed.netloc:
            return False, "Only absolute HTTPS URLs are eligible."
        return False, "Terms and rights for this exact item have not been verified."

class ProjectGutenbergAdapter(CatalogAdapter):
    source_id = "project_gutenberg"
    terms_url = "https://www.gutenberg.org/policy/terms_of_use.html"

class InternetArchiveAdapter(CatalogAdapter):
    source_id = "internet_archive"
    terms_url = "https://archive.org/about/terms.php"

class InstitutionalBooksAdapter(CatalogAdapter):
    source_id = "institutional_books_1_0"
    terms_url = "https://huggingface.co/datasets/institutional/institutional-books-1.0"

class CommonPileAdapter(CatalogAdapter):
    source_id = "common_pile"
    terms_url = "https://huggingface.co/collections/common-pile"
