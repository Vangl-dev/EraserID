from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class BenchmarkMetrics:
    """Métricas de conversão de um documento."""

    engine_name: str
    document_path: str
    document_category: str
    processing_time: float = 0.0
    characters_extracted: int = 0
    words: int = 0
    lines: int = 0
    pages_detected: int = 0
    pages_processed: int = 0
    titles_found: int = 0
    tables_detected: int = 0
    links_detected: int = 0
    images_detected: int = 0
    text_density: float = 0.0
    success: bool = True
    error_message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "engine": self.engine_name,
            "document": self.document_path,
            "category": self.document_category,
            "processing_time": round(self.processing_time, 4),
            "characters": self.characters_extracted,
            "words": self.words,
            "lines": self.lines,
            "pages_detected": self.pages_detected,
            "pages_processed": self.pages_processed,
            "titles": self.titles_found,
            "tables": self.tables_detected,
            "links": self.links_detected,
            "images": self.images_detected,
            "text_density": round(self.text_density, 2),
            "success": self.success,
            "error": self.error_message,
        }


@dataclass
class BenchmarkResult:
    """Resultado do benchmark para um engine."""

    engine_name: str
    metrics: list[BenchmarkMetrics] = field(default_factory=list)

    @property
    def total_documents(self) -> int:
        return len(self.metrics)

    @property
    def successful_documents(self) -> int:
        return sum(1 for m in self.metrics if m.success)

    @property
    def avg_processing_time(self) -> float:
        times = [m.processing_time for m in self.metrics if m.success]
        return sum(times) / len(times) if times else 0.0

    @property
    def total_characters(self) -> int:
        return sum(m.characters_extracted for m in self.metrics if m.success)

    @property
    def total_words(self) -> int:
        return sum(m.words for m in self.metrics if m.success)

    @property
    def avg_text_density(self) -> float:
        densities = [m.text_density for m in self.metrics if m.success]
        return sum(densities) / len(densities) if densities else 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "engine": self.engine_name,
            "total_documents": self.total_documents,
            "successful_documents": self.successful_documents,
            "avg_processing_time": round(self.avg_processing_time, 4),
            "total_characters": self.total_characters,
            "total_words": self.total_words,
            "avg_text_density": round(self.avg_text_density, 2),
            "metrics": [m.to_dict() for m in self.metrics],
        }
