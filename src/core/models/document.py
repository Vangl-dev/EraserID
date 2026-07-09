from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ConversionMetrics:
    pages_detected: int = 0
    pages_processed: int = 0
    characters_extracted: int = 0
    lines: int = 0
    words: int = 0
    processing_time: float = 0.0
    method_used: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "pages_detected": self.pages_detected,
            "pages_processed": self.pages_processed,
            "characters_extracted": self.characters_extracted,
            "lines": self.lines,
            "words": self.words,
            "processing_time": self.processing_time,
            "method_used": self.method_used,
        }


@dataclass(frozen=True)
class DocumentResult:
    original_path: Path
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    anonymized: bool = False
    mapping: dict[str, str] | None = None
    metrics: ConversionMetrics | None = None
