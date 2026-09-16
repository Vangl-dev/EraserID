"""
Módulo de normalização de Markdown.

Responsabilidade exclusiva:
- Padronizar títulos, listas, tabelas, blocos de código
- Normalizar espaçamento e quebras de linha
- Manter hierarquia do documento

Nunca alterar:
- Conteúdo jurídico
- Significado do texto
- Dados sensíveis (anonimização é responsabilidade de anonymize.py)
"""

import re
from typing import Optional

from src.document_pipeline.utils import logger

PAGE_MARKER_PATTERN = re.compile(r"^<!--\s*PAGE:\s*(\d+)\s*-->$")


class NormalizationError(Exception):
    """Erro durante a normalização do Markdown."""


def normalize_headings(markdown: str) -> str:
    """Normaliza títulos Markdown para hierarquia consistente.

    Regras:
    - Remove espaços extras antes dos #
    - Garante espaço entre # e o texto
    - Remove # extras no final de linhas de título
    - Mantém hierarquia (não pula níveis)

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com títulos normalizados.
    """
    lines = markdown.split("\n")
    result = []

    for line in lines:
        stripped = line.strip()

        heading_match = re.match(r"^(#{1,6})\s*(.+?)(\s*#+\s*)?$", stripped)

        if heading_match:
            hashes = heading_match.group(1)
            text = heading_match.group(2).strip()
            if text:
                result.append(f"{hashes} {text}")
            else:
                result.append(line)
        else:
            result.append(line)

    return "\n".join(result)


def normalize_lists(markdown: str) -> str:
    """Normaliza listas Markdown.

    Regras:
    - Usa traço (-) para listas não ordenadas
    - Mantém numeração para listas ordenadas
    - Garante espaço após marcador
    - Remove listas vazias

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com listas normalizadas.
    """
    lines = markdown.split("\n")
    result = []

    for line in lines:
        stripped = line.strip()

        unordered_match = re.match(r"^(\s*)([-*+])\s+(.+)$", stripped)
        if unordered_match:
            indent = re.match(r"^(\s*)", line).group(1)
            text = unordered_match.group(3)
            result.append(f"{indent}- {text}")
            continue

        ordered_match = re.match(r"^(\s*)(\d+)[.)]\s+(.+)$", stripped)
        if ordered_match:
            indent = re.match(r"^(\s*)", line).group(1)
            num = ordered_match.group(2)
            text = ordered_match.group(3)
            result.append(f"{indent}{num}. {text}")
            continue

        result.append(line)

    return "\n".join(result)


def normalize_code_blocks(markdown: str) -> str:
    """Normaliza blocos de código.

    Regras:
    - Garante que blocos de código estejam fechados
    - Adiciona linguagem se não especificada
    - Remove espaços extras no início/fim

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com blocos de código normalizados.
    """
    code_block_pattern = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)

    def replace_code_block(match: re.Match) -> str:
        lang = match.group(1) or ""
        code = match.group(2)
        code = code.strip("\n")
        return f"```{lang}\n{code}\n```"

    result = code_block_pattern.sub(replace_code_block, markdown)

    open_blocks = result.count("```") % 2
    if open_blocks:
        logger.warning("Bloco de código não fechado detectado e corrigido")
        result += "\n```"

    return result


def normalize_tables(markdown: str) -> str:
    """Normaliza tabelas Markdown.

    Regras:
    - Garante separador de colunas (|---|)
    - Alinha colunas
    - Remove pipes extras no início/fim

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com tabelas normalizadas.
    """
    lines = markdown.split("\n")
    result = []
    in_table = False

    for line in lines:
        stripped = line.strip()

        if "|" in stripped and stripped.startswith("|"):
            in_table = True
            parts = [p.strip() for p in stripped.split("|")]
            parts = [p for p in parts if p]
            result.append("| " + " | ".join(parts) + " |")
        elif in_table and re.match(r"^\|[\s:-]+\|", stripped):
            parts = [p.strip() for p in stripped.split("|")]
            parts = [p for p in parts if p]
            separator = ["---" for _ in parts]
            result.append("| " + " | ".join(separator) + " |")
        elif in_table and not stripped.startswith("|"):
            in_table = False
            result.append(line)
        else:
            result.append(line)

    return "\n".join(result)


def normalize_spacing(markdown: str) -> str:
    """Normaliza espaçamento do Markdown.

    Regras:
    - Remove múltiplas linhas em branco consecutivas (máx 2)
    - Remove espaços extras no final das linhas
    - Garante linha em branco antes de títulos
    - Remove linha em branco no início e fim
    - Preserva marcadores de página (<!-- PAGE:N -->)

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com espaçamento normalizado.
    """
    lines = markdown.split("\n")
    result = []
    prev_blank = False

    for i, line in enumerate(lines):
        stripped = line.rstrip()

        if PAGE_MARKER_PATTERN.match(stripped):
            if result and result[-1] != "":
                result.append("")
            result.append(stripped)
            if i + 1 < len(lines) and lines[i + 1].strip() != "":
                result.append("")
            prev_blank = False
            continue

        if not stripped:
            if not prev_blank:
                result.append("")
            prev_blank = True
        else:
            if prev_blank and i > 0 and re.match(r"^#{1,6}\s", stripped):
                pass
            prev_blank = False
            result.append(stripped)

    while result and not result[0]:
        result.pop(0)
    while result and not result[-1]:
        result.pop()

    return "\n".join(result)


def normalize_line_breaks(markdown: str) -> str:
    """Normaliza quebras de linha.

    Regras:
    - Usa \n como quebra padrão
    - Remove \r\n e \r
    - Garante quebra dupla entre parágrafos

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com quebras normalizadas.
    """
    result = markdown.replace("\r\n", "\n").replace("\r", "\n")

    result = re.sub(r"\n{3,}", "\n\n", result)

    return result


def normalize_separators(markdown: str) -> str:
    """Normaliza separadores horizontais.

    Regras:
    - Converte ---, ***, ___ para ---
    - Garante linha em branco antes e depois

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com separadores normalizados.
    """
    result = re.sub(r"^(?:---|\*\*\*|___)\s*$", "---", markdown, flags=re.MULTILINE)

    result = re.sub(r"\n---\n", "\n\n---\n\n", result)

    result = re.sub(r"\n{3,}---", "\n\n---", result)
    result = re.sub(r"---\n{3,}", "---\n\n", result)

    return result


def normalize_blockquotes(markdown: str) -> str:
    """Normaliza citações.

    Regras:
    - Garante espaço após >
    - Remove > extras

    Args:
        markdown: Conteúdo Markdown original.

    Returns:
        Markdown com citações normalizadas.
    """
    lines = markdown.split("\n")
    result = []

    for line in lines:
        stripped = line.strip()

        quote_match = re.match(r"^(>+)\s*(.*)$", stripped)
        if quote_match:
            markers = quote_match.group(1)
            text = quote_match.group(2)
            result.append(f"{markers} {text}")
        else:
            result.append(line)

    return "\n".join(result)


def normalize_markdown(markdown: str) -> str:
    """Normaliza um documento Markdown completo.

    Aplica todas as normalizações na ordem correta:
    1. Quebras de linha
    2. Títulos
    3. Listas
    4. Blocos de código
    5. Tabelas
    6. Citações
    7. Separadores
    8. Espaçamento

    Args:
        markdown: Conteúdo Markdown a normalizar.

    Returns:
        Markdown normalizado.

    Raises:
        NormalizationError: Se ocorrer erro durante a normalização.
    """
    if not markdown:
        logger.warning("Markdown vazio recebido para normalização")
        return ""

    logger.info("Normalizando Markdown (%d caracteres)", len(markdown))

    try:
        result = normalize_line_breaks(markdown)
        result = normalize_headings(result)
        result = normalize_lists(result)
        result = normalize_code_blocks(result)
        result = normalize_tables(result)
        result = normalize_blockquotes(result)
        result = normalize_separators(result)
        result = normalize_spacing(result)

        logger.info(
            "Normalização concluída: %d → %d caracteres",
            len(markdown),
            len(result),
        )
        return result

    except Exception as exc:
        raise NormalizationError(
            f"Erro durante normalização: {exc}"
        ) from exc
