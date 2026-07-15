import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ConversionMetrics:
    """Métricas de conversão."""

    characters: int = 0
    words: int = 0
    lines: int = 0
    pages: int = 0
    processing_time: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "characters": self.characters,
            "words": self.words,
            "lines": self.lines,
            "pages": self.pages,
            "processing_time": round(self.processing_time, 4),
        }


@dataclass
class AnonymizationMetrics:
    """Métricas de anonimização por tipo de dado."""

    found: int = 0
    anonymized: int = 0

    @property
    def coverage(self) -> float:
        return (self.anonymized / self.found * 100) if self.found > 0 else 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "found": self.found,
            "anonymized": self.anonymized,
            "coverage": round(self.coverage, 2),
        }


@dataclass
class NERMetrics:
    """Métricas de Named Entity Recognition."""

    persons_detected: int = 0
    organizations_detected: int = 0
    locations_detected: int = 0

    @property
    def total(self) -> int:
        return (
            self.persons_detected
            + self.organizations_detected
            + self.locations_detected
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "persons_detected": self.persons_detected,
            "organizations_detected": self.organizations_detected,
            "locations_detected": self.locations_detected,
            "total": self.total,
        }


@dataclass
class QualityMetrics:
    """Métricas completas de qualidade de um documento."""

    document_name: str = ""
    conversion: ConversionMetrics = field(default_factory=ConversionMetrics)
    anonymization: dict[str, AnonymizationMetrics] = field(default_factory=dict)
    ner: NERMetrics = field(default_factory=NERMetrics)

    @property
    def regex_coverage(self) -> float:
        """Cobertura de anonimização por regex."""
        total_found = sum(m.found for m in self.anonymization.values())
        total_anonymized = sum(m.anonymized for m in self.anonymization.values())
        return (total_anonymized / total_found * 100) if total_found > 0 else 0.0

    @property
    def ner_coverage(self) -> float:
        """Cobertura de detecção NER."""
        return 100.0 if self.ner.total > 0 else 0.0

    @property
    def overall_score(self) -> float:
        """Score geral de qualidade (0-100)."""
        scores = []

        if self.conversion.characters > 0:
            scores.append(100.0)

        if self.regex_coverage > 0:
            scores.append(self.regex_coverage)

        if self.ner_coverage > 0:
            scores.append(self.ner_coverage)

        return sum(scores) / len(scores) if scores else 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "document_name": self.document_name,
            "conversion": self.conversion.to_dict(),
            "anonymization": {k: v.to_dict() for k, v in self.anonymization.items()},
            "ner": self.ner.to_dict(),
            "coverage": {
                "regex": round(self.regex_coverage, 2),
                "ner": round(self.ner_coverage, 2),
                "overall": round(self.overall_score, 2),
            },
        }


class QualityEvaluator:
    """Avaliador de qualidade de documentos processados."""

    def __init__(self):
        self._patterns = {
            "cpf": re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
            "cnpj": re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b"),
            "processo": re.compile(r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b"),
            "telefone": re.compile(r"(?:\+55\s?)?\(?\d{2}\)?\s?\d{4,5}[\s\-]?\d{4}"),
            "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        }

    def evaluate(
        self,
        original_content: str,
        anonymized_content: str,
        metadata: dict[str, Any] | None = None,
        document_name: str = "",
    ) -> QualityMetrics:
        """Avalia a qualidade de um documento processado."""
        metrics = QualityMetrics(document_name=document_name)

        metrics.conversion = self._evaluate_conversion(original_content)

        metrics.anonymization = self._evaluate_anonymization(
            original_content, anonymized_content
        )

        metrics.ner = self._evaluate_ner(metadata or {})

        return metrics

    def _evaluate_conversion(self, content: str) -> ConversionMetrics:
        """Avalia métricas de conversão."""
        return ConversionMetrics(
            characters=len(content),
            words=len(content.split()) if content.strip() else 0,
            lines=content.count("\n")
            + (1 if content and not content.endswith("\n") else 0),
            pages=1,
        )

    def _evaluate_anonymization(
        self, original: str, anonymized: str
    ) -> dict[str, AnonymizationMetrics]:
        """Avalia métricas de anonimização."""
        metrics = {}

        for pattern_name, pattern in self._patterns.items():
            found = len(pattern.findall(original))
            anonymized_count = len(pattern.findall(anonymized))

            metrics[pattern_name] = AnonymizationMetrics(
                found=found,
                anonymized=found - anonymized_count,
            )

        return metrics

    def _evaluate_ner(self, metadata: dict[str, Any]) -> NERMetrics:
        """Avalia métricas de NER."""
        stats = metadata.get("anonymization_stats", {})
        categories = stats.get("categories_found", {})

        return NERMetrics(
            persons_detected=categories.get("PESSOA", 0),
            organizations_detected=categories.get("EMPRESA", 0),
            locations_detected=categories.get("LOCAL", 0),
        )

    def save_report(self, metrics: QualityMetrics, output_path: Path) -> Path:
        """Salva o relatório de qualidade em JSON."""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(metrics.to_dict(), f, ensure_ascii=False, indent=2)

        return output_path

    def load_report(self, report_path: Path) -> QualityMetrics:
        """Carrega um relatório de qualidade de JSON."""
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        metrics = QualityMetrics(document_name=data.get("document_name", ""))

        conv = data.get("conversion", {})
        metrics.conversion = ConversionMetrics(
            characters=conv.get("characters", 0),
            words=conv.get("words", 0),
            lines=conv.get("lines", 0),
            pages=conv.get("pages", 1),
            processing_time=conv.get("processing_time", 0.0),
        )

        for key, val in data.get("anonymization", {}).items():
            metrics.anonymization[key] = AnonymizationMetrics(
                found=val.get("found", 0),
                anonymized=val.get("anonymized", 0),
            )

        ner = data.get("ner", {})
        metrics.ner = NERMetrics(
            persons_detected=ner.get("persons_detected", 0),
            organizations_detected=ner.get("organizations_detected", 0),
            locations_detected=ner.get("locations_detected", 0),
        )

        return metrics
