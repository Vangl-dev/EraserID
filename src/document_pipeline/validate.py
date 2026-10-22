"""
Módulo de validação de Markdown.

Responsabilidade exclusiva:
- Validar sintaxe Markdown
- Verificar consistência de placeholders
- Detectar dados sensíveis remanescentes
- Gerar relatório de validação

Não implementa:
- Correção automática
- Anonimização
- Normalização
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from src.document_pipeline.anonymize import (
    ADDRESS_PATTERN,
    CEP_PATTERN,
    CNPJ_PATTERN,
    CONTA_PATTERN,
    CPF_PATTERN,
    PHONE_PATTERNS,
    RG_PATTERN,
)
from src.document_pipeline.utils import logger


@dataclass
class ValidationIssue:
    """Problema encontrado na validação."""
    severity: str
    message: str
    line: Optional[int] = None
    context: Optional[str] = None


@dataclass
class ValidationResult:
    """Resultado da validação."""
    valid: bool
    issues: list[ValidationIssue] = field(default_factory=list)
    stats: dict = field(default_factory=dict)
    sensitive_data: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Converte para dicionário serializável."""
        return {
            "valid": self.valid,
            "issues": [
                {
                    "severity": i.severity,
                    "message": i.message,
                    "line": i.line,
                    "context": i.context,
                }
                for i in self.issues
            ],
            "stats": self.stats,
            "sensitive_data": self.sensitive_data,
        }

    def to_json(self, indent: int = 2) -> str:
        """Converte para JSON."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


class MarkdownValidator:
    """Validador de Markdown para a pipeline EraserID."""

    SENSITIVE_PATTERNS = {
        "cpf": CPF_PATTERN,
        "cnpj": CNPJ_PATTERN,
        "rg": RG_PATTERN,
        "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "perfil": r"(?<![\w.@])@[A-Za-z0-9_](?:[A-Za-z0-9_.]{1,28}[A-Za-z0-9_])(?![\w@])",
        "oab": r"\bOAB\s*[/\-]?\s*[A-Z]{2}\b[ \t,:]*(?:n[º°o.]*)?[ \t]*(?:\d{1,3}(?:\.\d{3})+|\d{3,6})",
        "phone": PHONE_PATTERNS[0],
        "cep": CEP_PATTERN,
        "conta": CONTA_PATTERN,
        "endereco": ADDRESS_PATTERN.pattern,
    }

    PLACEHOLDER_PATTERN = r"\[[A-Z]+_\d{3}\]"

    def __init__(self) -> None:
        """Inicializa o validador."""
        self._issues: list[ValidationIssue] = []
        self._stats: dict = {}

    def _add_issue(
        self,
        severity: str,
        message: str,
        line: Optional[int] = None,
        context: Optional[str] = None,
    ) -> None:
        """Adiciona um problema à lista."""
        self._issues.append(ValidationIssue(
            severity=severity,
            message=message,
            line=line,
            context=context,
        ))

    def validate_markdown_syntax(self, text: str) -> None:
        """Valida sintaxe básica do Markdown."""
        logger.debug("Validando sintaxe Markdown")

        lines = text.split("\n")

        open_code_blocks = 0
        for i, line in enumerate(lines, 1):
            stripped = line.strip()

            if stripped.startswith("```"):
                open_code_blocks += 1 if open_code_blocks == 0 else -1
                if open_code_blocks < 0:
                    self._add_issue(
                        "error",
                        "Bloco de código extra não fechado",
                        line=i,
                        context=stripped[:50],
                    )
                    open_code_blocks = 0

        if open_code_blocks > 0:
            self._add_issue(
                "error",
                "Bloco de código não fechado",
                context="Fim do arquivo",
            )

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if re.match(r"^#{7,}", stripped):
                self._add_issue(
                    "warning",
                    "Título com mais de 6 níveis",
                    line=i,
                    context=stripped[:30],
                )

        for i, line in enumerate(lines, 1):
            if "\t" in line and not line.strip().startswith("```"):
                self._add_issue(
                    "info",
                    "Tabulação detectada (use espaços)",
                    line=i,
                )

    def validate_headings(self, text: str) -> None:
        """Valida hierarquia de títulos."""
        logger.debug("Validando títulos")

        lines = text.split("\n")
        prev_level = 0

        for i, line in enumerate(lines, 1):
            match = re.match(r"^(#{1,6})\s+(.+)$", line.strip())
            if match:
                level = len(match.group(1))
                if prev_level > 0 and level > prev_level + 1:
                    self._add_issue(
                        "warning",
                        f"Hierarquia de títulos quebrada (h{prev_level} → h{level})",
                        line=i,
                        context=match.group(2)[:30],
                    )
                prev_level = level

    def validate_lists(self, text: str) -> None:
        """Valida listas."""
        logger.debug("Validando listas")

        lines = text.split("\n")
        in_list = False

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            is_list_item = bool(re.match(r"^[-*+]\s+|^\d+[.)]\s+", stripped))

            if is_list_item and not in_list:
                in_list = True
            elif not is_list_item and in_list:
                if stripped and not stripped.startswith("#"):
                    pass
                in_list = False

    def validate_tables(self, text: str) -> None:
        """Valida tabelas."""
        logger.debug("Validando tabelas")

        lines = text.split("\n")
        in_table = False
        header_cols = 0

        for i, line in enumerate(lines, 1):
            stripped = line.strip()

            if stripped.startswith("|") and "|" in stripped[1:]:
                if not in_table:
                    in_table = True
                    header_cols = len([c for c in stripped.split("|") if c.strip()])
                elif re.match(r"^[\s|:-]+$", stripped):
                    sep_cols = len([c for c in stripped.split("|") if c.strip()])
                    if sep_cols != header_cols:
                        self._add_issue(
                            "error",
                            f"Número de colunas na separadora ({sep_cols}) "
                            f"diferente do cabeçalho ({header_cols})",
                            line=i,
                        )
            else:
                if in_table:
                    in_table = False
                    header_cols = 0

    def validate_placeholders(self, text: str) -> None:
        """Valida consistência dos placeholders."""
        logger.debug("Validando placeholders")

        placeholders = re.findall(self.PLACEHOLDER_PATTERN, text)

        prefix_count: dict[str, int] = {}
        for ph in placeholders:
            match = re.match(r"\[([A-Z]+)_\d{3}\]", ph)
            if match:
                prefix = match.group(1)
                prefix_count[prefix] = prefix_count.get(prefix, 0) + 1

        self._stats["placeholders"] = len(placeholders)
        self._stats["placeholder_types"] = prefix_count

        seen: dict[str, list[str]] = {}
        for ph in placeholders:
            match = re.match(r"\[([A-Z]+)_(\d{3})\]", ph)
            if match:
                prefix = match.group(1)
                num = match.group(2)
                key = f"{prefix}_{num}"
                if key not in seen:
                    seen[key] = []
                seen[key].append(ph)

        for key, occurrences in seen.items():
            if len(set(occurrences)) > 1:
                self._add_issue(
                    "error",
                    f"Placeholder inconsistente: {key}",
                    context=f"Valores: {set(occurrences)}",
                )

    def detect_sensitive_data(self, text: str) -> list[str]:
        """Detecta dados sensíveis remanescentes.

        Retorna só o tipo e a linha: o relatório é gravado em disco e não pode
        conter o dado em claro (OBS-1). Toda linha é verificada, inclusive as que
        começam com placeholder (OBS-3).
        """
        logger.debug("Detectando dados sensíveis")

        found = []
        lines = text.split("\n")

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            for data_type, pattern in self.SENSITIVE_PATTERNS.items():
                matches = re.findall(pattern, stripped)
                for match in matches:
                    if not re.match(self.PLACEHOLDER_PATTERN, match):
                        found.append(f"{data_type} (linha {i})")

        self._stats["sensitive_data_found"] = len(found)
        return found

    def validate_page_markers(self, text: str) -> None:
        """Valida marcadores de página (<!-- PAGE:N -->).

        Verifica:
        - Primeira página = 1
        - Numeração crescente
        - Nenhuma página duplicada
        - Nenhuma página fora de ordem
        """
        logger.debug("Validando marcadores de página")

        pattern = re.compile(r"<!--\s*PAGE:\s*(\d+)\s*-->")
        matches = pattern.findall(text)

        if not matches:
            self._add_issue(
                "warning",
                "Nenhum marcador de página encontrado",
            )
            self._stats["page_markers"] = 0
            return

        pages = [int(m) for m in matches]
        self._stats["page_markers"] = len(pages)
        self._stats["page_range"] = f"{pages[0]}-{pages[-1]}"

        if pages[0] != 1:
            self._add_issue(
                "error",
                f"Primeira página deve ser 1, encontrada: {pages[0]}",
            )

        seen = set()
        for i, page in enumerate(pages):
            if page in seen:
                self._add_issue(
                    "error",
                    f"Página duplicada: {page}",
                    line=text[:text.find(f"<!-- PAGE:{page} -->")].count("\n") + 1,
                )
            seen.add(page)

            if i > 0 and page <= pages[i - 1]:
                self._add_issue(
                    "error",
                    f"Página fora de ordem: {page} (anterior: {pages[i - 1]})",
                    line=text[:text.find(f"<!-- PAGE:{page} -->")].count("\n") + 1,
                )

    def validate(self, text: str) -> ValidationResult:
        """Executa todas as validações.

        Args:
            text: Conteúdo Markdown a validar.

        Returns:
            ValidationResult com o resultado da validação.
        """
        if not text:
            return ValidationResult(
                valid=False,
                issues=[ValidationIssue("error", "Documento vazio")],
                stats={"lines": 0, "chars": 0},
            )

        logger.info("Iniciando validação (%d caracteres)", len(text))

        self._issues = []
        self._stats = {}

        lines = text.split("\n")
        self._stats["lines"] = len(lines)
        self._stats["chars"] = len(text)
        self._stats["headings"] = len(re.findall(r"^#{1,6}\s+", text, re.MULTILINE))
        self._stats["lists"] = len(re.findall(r"^[-*+]\s+|^\d+[.)]\s+", text, re.MULTILINE))
        self._stats["tables"] = text.count("|---|") + text.count("| --- |")
        self._stats["code_blocks"] = text.count("```") // 2

        self.validate_markdown_syntax(text)
        self.validate_headings(text)
        self.validate_lists(text)
        self.validate_tables(text)
        self.validate_placeholders(text)
        self.validate_page_markers(text)
        sensitive = self.detect_sensitive_data(text)

        errors = sum(1 for i in self._issues if i.severity == "error")
        warnings = sum(1 for i in self._issues if i.severity == "warning")

        valid = errors == 0 and len(sensitive) == 0

        logger.info(
            "Validação concluída: %s (erros: %d, avisos: %d, sensíveis: %d)",
            "VÁLIDO" if valid else "INVÁLIDO",
            errors,
            warnings,
            len(sensitive),
        )

        return ValidationResult(
            valid=valid,
            issues=self._issues,
            stats=self._stats,
            sensitive_data=sensitive,
        )


def validate_markdown(text: str) -> ValidationResult:
    """Função de conveniência para validar Markdown.

    Args:
        text: Conteúdo Markdown a validar.

    Returns:
        ValidationResult com o resultado da validação.
    """
    validator = MarkdownValidator()
    return validator.validate(text)


def save_validation_report(
    result: ValidationResult,
    output_path: Path,
) -> None:
    """Salva o relatório de validação em JSON.

    Args:
        result: Resultado da validação.
        output_path: Caminho do arquivo de saída.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(result.to_json(), encoding="utf-8")
    logger.info("Relatório de validação salvo em: %s", output_path)
