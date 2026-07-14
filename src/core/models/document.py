from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Any


class AnonymizationState(Enum):
    """Estado da anonimização de um documento."""

    NOT_REQUESTED = auto()
    PROCESSED_NO_CHANGES = auto()
    PROCESSED_WITH_CHANGES = auto()
    FAILED = auto()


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
    anonymization_state: AnonymizationState = AnonymizationState.NOT_REQUESTED
    mapping: dict[str, str] | None = None
    metrics: ConversionMetrics | None = None

    @property
    def anonymized(self) -> bool:
        return self.anonymization_state == AnonymizationState.PROCESSED_WITH_CHANGES
