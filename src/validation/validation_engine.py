import json
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class ValidationLevel(Enum):
    """Níveis de validação de segurança."""

    VERDE = "verde"
    AMARELO = "amarelo"
    LARANJA = "laranja"
    VERMELHO = "vermelho"


@dataclass
class ResidualEntity:
    """Entidade residual encontrada no documento."""

    type: str
    value: str
    position: int = 0
    severity: str = "low"

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "value": self.value,
            "position": self.position,
            "severity": self.severity,
        }


@dataclass
class ValidationResult:
    """Resultado da validação de segurança."""

    document_name: str = ""
    level: ValidationLevel = ValidationLevel.VERDE
    score: int = 100
    residual_entities: list[ResidualEntity] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    checks_passed: list[str] = field(default_factory=list)
    checks_failed: list[str] = field(default_factory=list)

    @property
    def total_residual(self) -> int:
        return len(self.residual_entities)

    @property
    def is_safe(self) -> bool:
        return self.level == ValidationLevel.VERDE

    def to_dict(self) -> dict[str, Any]:
        return {
            "document_name": self.document_name,
            "level": self.level.value,
            "score": self.score,
            "total_residual_entities": self.total_residual,
            "residual_entities": [e.to_dict() for e in self.residual_entities],
            "recommendations": self.recommendations,
            "checks_passed": self.checks_passed,
            "checks_failed": self.checks_failed,
            "is_safe": self.is_safe,
        }


@dataclass
class ValidationCheck:
    """Resultado de uma verificação individual."""

    name: str
    passed: bool
    found: int = 0
    message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "passed": self.passed,
            "found": self.found,
            "message": self.message,
        }


class ValidationEngine:
    """Motor de validação de segurança para envio a IA.

    Analisa o documento anonimizado e gera um parecer técnico
    indicando se o documento está apto para ser enviado a uma IA.
    """

    def __init__(self):
        self._patterns = {
            "cpf": re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
            "cnpj": re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b"),
            "processo": re.compile(r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b"),
            "rg": re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}-?\d\b"),
            "oab": re.compile(
                r"(?:OAB[/\-][A-Z]{2}\s*(?:n[oº°]?\s*)?\.?\d{3,6}|"
                r"OAB\s+n[oº°]?\s*\.?\d{3,6}(?:[/\-][A-Z]{2})?|"
                r"\d{4,6}/[A-Z]{2})"
            ),
            "telefone": re.compile(r"(?:\+55\s?)?\(?\d{2}\)?\s?\d{4,5}[\s\-]?\d{4}"),
            "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
            "url": re.compile(
                r"https?://(?:www\.)?[\w\-]+(?:\.[\w\-]+)+(?:/[\w\-./?%&=]*)?"
            ),
            "ip": re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"),
        }

        self._severity_map = {
            "cpf": "high",
            "cnpj": "high",
            "processo": "high",
            "rg": "high",
            "oab": "medium",
            "telefone": "medium",
            "email": "medium",
            "url": "low",
            "ip": "low",
        }

        self._weight_map = {
            "cpf": 20,
            "cnpj": 20,
            "processo": 20,
            "rg": 15,
            "oab": 10,
            "telefone": 10,
            "email": 10,
            "url": 5,
            "ip": 5,
            "pessoa": 25,
            "empresa": 20,
            "local": 10,
        }

    def validate(
        self,
        anonymized_content: str,
        metadata: dict[str, Any] | None = None,
        document_name: str = "",
    ) -> ValidationResult:
        """Valida o documento anonimizado."""
        result = ValidationResult(document_name=document_name)

        checks = []

        checks.extend(self._check_structured_data(anonymized_content, result))

        checks.extend(self._check_named_entities(metadata or {}, result))

        self._calculate_level(result)

        self._generate_recommendations(result)

        result.checks_passed = [c.name for c in checks if c.passed]
        result.checks_failed = [c.name for c in checks if not c.passed]

        return result

    def _check_structured_data(
        self, content: str, result: ValidationResult
    ) -> list[ValidationCheck]:
        """Verifica dados estruturados residuais."""
        checks = []

        for pattern_name, pattern in self._patterns.items():
            matches = pattern.findall(content)
            found = len(matches)

            check = ValidationCheck(
                name=f"residual_{pattern_name}",
                passed=found == 0,
                found=found,
                message=f"{found} {pattern_name}(s) encontrado(s)" if found > 0 else "",
            )
            checks.append(check)

            for match in matches:
                result.residual_entities.append(
                    ResidualEntity(
                        type=pattern_name,
                        value=match,
                        severity=self._severity_map.get(pattern_name, "low"),
                    )
                )

        return checks

    def _check_named_entities(
        self, metadata: dict[str, Any], result: ValidationResult
    ) -> list[ValidationCheck]:
        """Verifica entidades nomeadas residuais."""
        checks = []

        stats = metadata.get("anonymization_stats", {})
        categories = stats.get("categories_found", {})

        ner_stats = metadata.get("ner_stats", {})
        ner_categories = ner_stats.get("categories_found", {})

        all_categories = {**categories, **ner_categories}

        entity_types = {
            "PESSOA": ("pessoa", "Pessoas"),
            "EMPRESA": ("empresa", "Empresas"),
            "LOCAL": ("local", "Locais"),
        }

        for spaCy_label, (key, label) in entity_types.items():
            detected = all_categories.get(spaCy_label, 0)

            check = ValidationCheck(
                name=f"residual_{key}",
                passed=detected == 0,
                found=detected,
                message=(
                    f"{detected} {label.lower()} detectada(s)" if detected > 0 else ""
                ),
            )
            checks.append(check)

            if detected > 0:
                for i in range(detected):
                    result.residual_entities.append(
                        ResidualEntity(
                            type=key,
                            value=f"[{spaCy_label}_{i + 1:03d}]",
                            severity="medium" if key == "pessoa" else "low",
                        )
                    )

        return checks

    def _calculate_level(self, result: ValidationResult) -> None:
        """Calcula o nível de validação."""
        score = 100

        for entity in result.residual_entities:
            weight = self._weight_map.get(entity.type, 5)
            score -= weight

        score = max(0, score)
        result.score = score

        if score >= 90:
            result.level = ValidationLevel.VERDE
        elif score >= 70:
            result.level = ValidationLevel.AMARELO
        elif score >= 50:
            result.level = ValidationLevel.LARANJA
        else:
            result.level = ValidationLevel.VERMELHO

    def _generate_recommendations(self, result: ValidationResult) -> None:
        """Gera recomendações baseadas nas entidades residuais."""
        if not result.residual_entities:
            result.recommendations.append("Todos os identificadores foram removidos.")
            return

        by_type: dict[str, int] = {}
        for entity in result.residual_entities:
            by_type[entity.type] = by_type.get(entity.type, 0) + 1

        type_labels = {
            "cpf": "CPF(s)",
            "cnpj": "CNPJ(s)",
            "processo": "processo(s)",
            "rg": "RG(s)",
            "oab": "OAB(s)",
            "telefone": "telefone(s)",
            "email": "email(s)",
            "pessoa": "nome(s) próprio(s)",
            "empresa": "empresa(s)",
            "local": "localidade(s)",
            "url": "URL(s)",
            "ip": "endereço(s) IP",
        }

        for entity_type, count in by_type.items():
            label = type_labels.get(entity_type, entity_type)
            result.recommendations.append(f"Permanecem {count} {label}.")

        if result.level in (ValidationLevel.LARANJA, ValidationLevel.VERMELHO):
            result.recommendations.append(
                "Revisão manual recomendada antes do envio a IA."
            )

        if result.level == ValidationLevel.VERMELHO:
            result.recommendations.append("Documento NÃO recomendado para envio a IA.")

    def save_report(self, result: ValidationResult, output_path: Path) -> Path:
        """Salva o relatório de validação em JSON."""
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result.to_dict(), f, ensure_ascii=False, indent=2)

        return output_path

    def load_report(self, report_path: Path) -> ValidationResult:
        """Carrega um relatório de validação de JSON."""
        with open(report_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        result = ValidationResult(
            document_name=data.get("document_name", ""),
            level=ValidationLevel(data.get("level", "verde")),
            score=data.get("score", 100),
            recommendations=data.get("recommendations", []),
            checks_passed=data.get("checks_passed", []),
            checks_failed=data.get("checks_failed", []),
        )

        for entity_data in data.get("residual_entities", []):
            result.residual_entities.append(
                ResidualEntity(
                    type=entity_data.get("type", ""),
                    value=entity_data.get("value", ""),
                    position=entity_data.get("position", 0),
                    severity=entity_data.get("severity", "low"),
                )
            )

        return result
