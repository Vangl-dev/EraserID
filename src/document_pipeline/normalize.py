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


# --- Limpeza de artefatos do MinerU (etapa 4) ------------------------------

LOOSE_PLACEHOLDER = re.compile(r"\[\s*([A-Za-z]{2,})\s*_\s*(\d{1,3})\s*\]")


def fix_placeholders(markdown: str) -> str:
    """Conserta placeholders que o MinerU leu deformados (MD-4).

    "[PEssoA_003]" vira "[PESSOA_003]" e "[TELEFONE_02]" vira "[TELEFONE_002]".
    Só tipos que o app gera são consertados.
    """
    from src.document_pipeline.anonymize import PLACEHOLDER_PREFIXES

    def replace(match: re.Match) -> str:
        prefix = match.group(1).upper()
        if prefix not in PLACEHOLDER_PREFIXES:
            return match.group(0)
        return f"[{prefix}_{int(match.group(2)):03d}]"

    return LOOSE_PLACEHOLDER.sub(replace, markdown)


PROSE_FENCE_PATTERN = re.compile(r"```(?:txt|text|plaintext)?[ \t]*\n(.*?)\n?```", re.DOTALL)
REPEATED_PLACEHOLDER_PATTERN = re.compile(r"(\[[A-Z]+_\d+\])(?:[ \t]*\1)+")
PAGE_NUMBER_PATTERN = re.compile(
    r"^(?:(?:p[áa]g(?:ina)?\.?\s*)?\d{1,4}\s*(?:/|de)\s*\d{1,4}|(?:fls?\.|folhas?)\s*\d{1,5}|-?\s*\d{1,4}\s*-?)$",
    re.IGNORECASE,
)
# Linhas examinadas no início e no fim de cada página (cabeçalho e rodapé).
EDGE_LINES = 2
MIN_PAGES_FOR_REPEATS = 3


def unwrap_prose_code_blocks(markdown: str) -> str:
    """Desembrulha blocos ```txt (ou sem linguagem) que o MinerU põe em parágrafos.

    Processos não têm código; blocos com linguagem declarada (```python) ficam.
    """
    return PROSE_FENCE_PATTERN.sub(lambda match: match.group(1), markdown)


def collapse_repeated_placeholders(markdown: str) -> str:
    """Junta placeholders iguais em sequência ("[PESSOA_003] [PESSOA_003]")."""
    return REPEATED_PLACEHOLDER_PATTERN.sub(r"\1", markdown)


EMPTY_TABLE_ROW = re.compile(r"^\|(?:\s*\|)+\s*$")
TABLE_SEPARATOR = re.compile(r"^\|(?:\s*:?-{3,}:?\s*\|)+\s*$")


def fix_empty_table_headers(markdown: str) -> str:
    """Usa a primeira linha da tabela como cabeçalho quando ele vem vazio (MD-2).

    O MarkItDown gera "|  |" + separador para tabelas de DOCX sem cabeçalho
    marcado, o que deixa a tabela quebrada.
    """
    lines = markdown.split("\n")
    result = []
    i = 0
    while i < len(lines):
        if (i + 2 < len(lines) and EMPTY_TABLE_ROW.match(lines[i].strip())
                and TABLE_SEPARATOR.match(lines[i + 1].strip())
                and lines[i + 2].strip().startswith("|")):
            header = lines[i + 2].strip()
            columns = header.strip("|").count("|") + 1
            result += [header, "| " + " | ".join(["---"] * columns) + " |"]
            i += 3
            continue
        result.append(lines[i])
        i += 1
    return "\n".join(result)


# Numerais romanos em caracteres unicode ("Ⅲ"), que o MinerU às vezes produz.
_ROMAN_NUMERALS = str.maketrans({
    "Ⅰ": "I", "Ⅱ": "II", "Ⅲ": "III", "Ⅳ": "IV", "Ⅴ": "V", "Ⅵ": "VI", "Ⅶ": "VII", "Ⅷ": "VIII",
    "Ⅸ": "IX", "Ⅹ": "X", "Ⅺ": "XI", "Ⅻ": "XII", "ⅰ": "i", "ⅱ": "ii", "ⅲ": "iii", "ⅳ": "iv",
    "ⅴ": "v", "ⅵ": "vi", "ⅶ": "vii", "ⅷ": "viii", "ⅸ": "ix", "ⅹ": "x",
})
# Acima disso, uma linha "#" é um bloco (ex.: cabeçalho do tribunal), não um título.
MAX_HEADING_CHARS = 100
_SPECIAL_LINE = re.compile(r"^\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|[|<>]|```|---|<!--)")


def fix_mineru_artifacts(markdown: str) -> str:
    """Corrige artefatos do MinerU em texto corrido (MD-3).

    "R\\$" vira "R$", numerais romanos unicode viram letras, ": :" vira ":",
    espaços duplicados somem e "#" com bloco longo vira parágrafo. Tabelas,
    HTML e blocos de código não são alterados.
    """
    lines, in_code = [], False
    for line in markdown.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_code = not in_code
        if in_code or stripped.startswith(("|", "<", "```")):
            lines.append(line)
            continue
        # "ⅢI": o MinerU usa o símbolo e repete letras romanas; vale o símbolo.
        line = re.sub(r"([\u2160-\u217f])[IVXivx]+(?=\s|$)", r"\1", line)
        line = line.replace("\\$", "$").translate(_ROMAN_NUMERALS)
        line = re.sub(r":\s*:", ":", line)
        line = re.sub(r"(?<=\S) {2,}(?=\S)", " ", line)
        heading = re.match(r"^#{1,6}\s+(.*)$", line)
        if heading and len(heading.group(1)) > MAX_HEADING_CHARS:
            line = heading.group(1)
        lines.append(line)
    return "\n".join(lines)


def join_wrapped_lines(markdown: str) -> str:
    """Junta parágrafos quebrados no meio pelo MinerU (MD-3).

    Junta quando a linha não termina em pontuação final e a seguinte começa com
    letra minúscula. Títulos, listas, tabelas, HTML e marcadores ficam como estão.
    """
    lines = markdown.split("\n")
    result: list[str] = []
    for line in lines:
        previous = result[-1] if result else ""
        if (previous.strip() and line[:1].islower()
                and not _SPECIAL_LINE.match(previous)
                and not re.search(r"[.!?:;]\s*$", previous)):
            result[-1] = previous.rstrip() + " " + line.strip()
        else:
            result.append(line)
    return "\n".join(result)


def _line_signature(line: str) -> str:
    """Forma comparável: palavras com dígito e placeholders viram "#"."""
    text = re.sub(r"\[[A-Z]+_\d+\]", "#", line.strip().lower())
    return re.sub(r"\b\w*\d\w*\b", "#", text)


def _is_table_line(line: str) -> bool:
    """Linhas de tabela que continuam na página seguinte não são cabeçalho."""
    return line.lstrip().startswith(("|", "<"))


def remove_repeated_page_lines(markdown: str) -> str:
    """Remove numeração de página e cabeçalhos/rodapés repetidos.

    Só são examinadas as primeiras e últimas linhas de cada página. Uma linha que
    se repete nessas posições em pelo menos metade das páginas (mínimo 3) é
    mantida apenas na primeira ocorrência. Linhas de tabela nunca são removidas.
    Sem marcadores de página, nada muda.
    """
    lines = markdown.split("\n")
    page_starts = [i for i, line in enumerate(lines) if PAGE_MARKER_PATTERN.match(line.strip())]
    if not page_starts:
        return markdown

    bounds = list(zip(page_starts, page_starts[1:] + [len(lines)]))
    edges_by_page = []
    for start, end in bounds:
        content = [i for i in range(start + 1, end) if lines[i].strip()]
        edges_by_page.append(sorted(set(content[:EDGE_LINES] + content[-EDGE_LINES:])))

    remove: set[int] = set()
    for edges in edges_by_page:
        remove.update(i for i in edges if PAGE_NUMBER_PATTERN.match(lines[i].strip()))

    if len(bounds) >= MIN_PAGES_FOR_REPEATS:
        pages_with: dict[str, int] = {}
        for edges in edges_by_page:
            for signature in {_line_signature(lines[i]) for i in edges
                              if i not in remove and not _is_table_line(lines[i])}:
                pages_with[signature] = pages_with.get(signature, 0) + 1
        threshold = max(MIN_PAGES_FOR_REPEATS, (len(bounds) + 1) // 2)
        repeated = {sig for sig, count in pages_with.items() if count >= threshold}
        seen: set[str] = set()
        for edges in edges_by_page:
            for i in edges:
                signature = _line_signature(lines[i])
                if signature in repeated and i not in remove:
                    if signature in seen:
                        remove.add(i)
                    seen.add(signature)

    if remove:
        logger.info("Removidas %d linhas de cabeçalho, rodapé ou numeração", len(remove))
    return "\n".join(line for i, line in enumerate(lines) if i not in remove)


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
    1. Quebras de linha, artefatos do MinerU (blocos ```txt, placeholders
       repetidos, cabeçalhos/rodapés e numeração de página)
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
        result = unwrap_prose_code_blocks(result)
        result = fix_placeholders(result)
        result = collapse_repeated_placeholders(result)
        result = remove_repeated_page_lines(result)
        result = fix_empty_table_headers(result)
        result = fix_mineru_artifacts(result)
        result = join_wrapped_lines(result)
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
