"""
Tarja local de dados pessoais em PDF, antes de qualquer envio externo.

Responsabilidade exclusiva:
- Detectar dados pessoais no texto do PDF (anonimizador oficial)
- Remover o texto sensível do arquivo (não apenas cobri-lo)
- Escrever o placeholder no lugar de cada dado
- Apagar metadados, anexos, links e scripts
- Conferir o arquivo final e bloquear o envio se algum dado restar

Somente PDFs digitais são aceitos. Páginas digitalizadas (imagem) são
recusadas: sem OCR local não há como localizar o texto da imagem.
"""

from __future__ import annotations

import re
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import fitz

from src.document_pipeline.anonymize import Anonymizer
from src.document_pipeline.utils import logger

# Página com menos texto do que isso e com imagem é tratada como digitalizada.
MIN_PAGE_TEXT_CHARS = 20
# Imagens que cobrem esta fração da página podem conter texto digitalizado.
MAX_IMAGE_AREA_RATIO = 0.3
MIN_FONT_SIZE = 4.0
MAX_FONT_SIZE = 9.0
# Altura de linha do Helvetica (~1,2x a fonte): o placeholder não invade a linha vizinha.
LINE_HEIGHT_FACTOR = 1.25

PLACEHOLDER_RE = re.compile(r"\[([A-Z]+)_\d+\]")
IGNORED_METADATA = {"format", "encryption"}


class RedactionError(Exception):
    """Erro na tarja do documento. Nada deve ser enviado."""


class RedactionUnsupportedError(RedactionError):
    """Documento que não pode ser tarjado com segurança."""


class RedactionLeakError(RedactionError):
    """A conferência encontrou dados pessoais no arquivo tarjado."""


@dataclass
class RedactionResult:
    """Resultado da tarja. ``mapping`` contém dados pessoais: uso local."""

    pdf_path: Path
    mapping: dict[str, str] = field(default_factory=dict)
    pages: int = 0
    redactions: int = 0
    missing_placeholders: int = 0
    manual_areas: int = 0
    image_pages: list[int] = field(default_factory=list)  # 1-based

    def summary(self) -> dict:
        """Resumo sem dados pessoais, seguro para metadados e logs."""
        by_type = Counter(_placeholder_type(p) for p in set(self.mapping.values()))
        return {
            "pages": self.pages,
            "detected": len(self.mapping),
            "redactions": self.redactions,
            "missing_placeholders": self.missing_placeholders,
            "manual_areas": self.manual_areas,
            "by_type": dict(sorted(by_type.items())),
        }


def _placeholder_type(placeholder: str) -> str:
    match = PLACEHOLDER_RE.fullmatch(placeholder)
    return match.group(1) if match else "OUTRO"


def _normalize(text: str) -> str:
    return " ".join(text.split()).casefold()


def _ensure_digital(doc: fitz.Document) -> None:
    """Recusa páginas digitalizadas, cujo texto não pode ser tarjado."""
    for page in doc:
        number = page.number + 1
        page_area = abs(page.rect)
        image_area = sum(
            abs(fitz.Rect(info["bbox"]) & page.rect) for info in page.get_image_info()
        )
        if len(page.get_text().strip()) < MIN_PAGE_TEXT_CHARS and page.get_images():
            raise RedactionUnsupportedError(
                f"Proteção de dados: a página {number} parece digitalizada (imagem). "
                "PDFs digitalizados ainda não podem ser enviados ao MinerU com segurança."
            )
        if page_area and image_area / page_area >= MAX_IMAGE_AREA_RATIO:
            raise RedactionUnsupportedError(
                f"Proteção de dados: a página {number} contém imagem grande, que pode ter "
                "texto digitalizado. Esse tipo de página ainda não pode ser enviado ao "
                "MinerU com segurança."
            )


# Quebras de linha que partem um dado ao meio: e-mail, domínio, número com separador.
BROKEN_LINE_PATTERNS = (
    re.compile(r"\s*\n\s*(?=[.@])"),
    re.compile(r"(?<=@)\s*\n\s*"),
    re.compile(r"(?<=[a-z0-9]\.)\n\s*(?=[a-z0-9])"),
    re.compile(r"(?<=\d[-./])\s*\n\s*(?=\d)"),
)


def _join_broken_lines(text: str) -> str:
    for pattern in BROKEN_LINE_PATTERNS:
        text = pattern.sub("", text)
    return text


def _detection_text(doc: fitz.Document) -> str:
    """Um bloco (parágrafo) por linha, com espaços normalizados.

    Texto justificado sai do PDF com quebras de linha entre as palavras, o que
    impede o anonimizador de reconhecer nomes compostos. E-mails e números
    partidos no fim da linha são reunidos.
    """
    blocks = []
    for page in doc:
        for block in page.get_text("blocks"):
            if block[6] == 0:  # bloco de texto
                blocks.append(" ".join(_join_broken_lines(block[4]).split()))
    return "\n".join(blocks)


def _search_values(original: str) -> list[str]:
    """Trechos a localizar no PDF para um valor detectado.

    Um valor pode conter outro placeholder (ex.: endereço com [CEP_001]); nesse
    caso cada trecho restante é localizado separadamente.
    """
    if not PLACEHOLDER_RE.search(original):
        return [original]
    parts = (part.strip(" ,;-") for part in PLACEHOLDER_RE.split(original)[::2])
    return [part for part in parts if len(part) >= 3]


SEARCH_FLAGS = (fitz.TEXT_DEHYPHENATE | fitz.TEXT_PRESERVE_WHITESPACE
                | fitz.TEXT_PRESERVE_LIGATURES | fitz.TEXT_MEDIABOX_CLIP)


@dataclass
class _PageWords:
    """Palavras da página e o texto delas colado, sem espaços, para busca rápida."""

    page: fitz.Page
    words: list
    starts: list[int]
    glued: str
    normalized: str
    textpage: fitz.TextPage
    _found: dict[str, list[fitz.Rect]] = field(default_factory=dict)

    @classmethod
    def build(cls, page: fitz.Page) -> "_PageWords":
        words = page.get_text("words")
        starts, position = [], 0
        for word in words:
            starts.append(position)
            position += len(word[4].casefold())
        glued = "".join(word[4].casefold() for word in words)
        textpage = page.get_textpage(flags=SEARCH_FLAGS)
        return cls(page, words, starts, glued, _normalize(page.get_text()), textpage)

    def search(self, text: str) -> list[fitz.Rect]:
        """Busca na página inteira, com cache (uma leitura da página por trecho)."""
        if text not in self._found:
            self._found[text] = self.page.search_for(text, textpage=self.textpage)
        return self._found[text]


def _find_word_hits(index: _PageWords, value: str) -> list[tuple[list[int], int]]:
    """Ocorrências de ``value`` na sequência de palavras da página.

    A comparação ignora espaços, então o dado é encontrado mesmo partido entre
    linhas ("exemplo" + ".com.br") ou com pontuação colada ("FERREIRA,").
    A ocorrência precisa começar e terminar em fronteira de palavra.

    Returns:
        (índices das palavras, posição do início do dado na primeira palavra).
    """
    compact = "".join(value.casefold().split())
    glued = index.glued
    hits = []
    found = glued.find(compact) if compact else -1
    while found >= 0:
        finish = found + len(compact)
        first = bisect_right(index.starts, found) - 1
        last = bisect_right(index.starts, finish - 1) - 1
        last_end = index.starts[last] + len(index.words[last][4].casefold())
        # Fronteira: início/fim de palavra, ou pontuação colada ao dado.
        if ((found == index.starts[first] or not glued[found - 1].isalnum())
                and (finish == last_end or not glued[finish].isalnum())):
            hits.append((list(range(first, last + 1)), found - index.starts[first]))
        found = glued.find(compact, found + 1)
    return hits


def _hit_rects(index: _PageWords, hit: list[int], offset: int, value: str) -> list[fitz.Rect]:
    """Um retângulo por linha ocupada pela ocorrência."""
    remaining = len("".join(value.casefold().split()))
    lines: list[fitz.Rect] = []
    for position, word_index in enumerate(hit):
        word = index.words[word_index]
        text = word[4].casefold()
        begin = offset if position == 0 else 0
        part = text[begin:begin + remaining]
        remaining -= len(part)
        rect = fitz.Rect(word[:4])
        if part != text:
            # Restringe ao trecho exato, preservando a pontuação vizinha.
            inside = [found for found in index.search(part)
                      if abs(found & rect) >= 0.5 * abs(found) > 0]
            if inside:
                rect = inside[0]
        # Agrupa por linha visual: em texto justificado cada palavra pode vir
        # como uma "linha" própria do PDF.
        same_line = next((line for line in lines
                          if abs((line.y0 + line.y1) - (rect.y0 + rect.y1)) < line.height), None)
        if same_line is None:
            lines.append(rect)
        else:
            lines[lines.index(same_line)] = same_line | rect
    return lines


MARKER_FONT = fitz.Font("helv")


def _font_size(marker: str, rect: fitz.Rect) -> float:
    width_at_1pt = MARKER_FONT.text_length(marker, fontsize=1)
    fitted = min(MAX_FONT_SIZE, (rect.width - 1) / width_at_1pt, rect.height / LINE_HEIGHT_FACTOR)
    return max(MIN_FONT_SIZE, fitted)


def _covered(rect: fitz.Rect, existing: list[fitz.Rect]) -> bool:
    """Se metade ou mais de ``rect`` já está tarjada."""
    area = rect.width * rect.height
    if area <= 0:
        return False
    x0, y0, x1, y1 = rect
    for other in existing:
        width = min(x1, other.x1) - max(x0, other.x0)
        height = min(y1, other.y1) - max(y0, other.y0)
        if width > 0 and height > 0 and width * height >= 0.5 * area:
            return True
    return False


def _mark_page(page: fitz.Page, values: list[tuple[str, str]]) -> list:
    """Marca as tarjas de uma página, na ordem recebida (mais longos primeiro).

    Returns:
        Os placeholders a escrever: [(retângulo, placeholder)].
    """
    index = _PageWords.build(page)
    marked: list[fitz.Rect] = []
    markers = []
    for value, marker in values:
        hits = [_hit_rects(index, hit, offset, value)
                for hit, offset in _find_word_hits(index, value)]
        if not hits and _normalize(value) in index.normalized:
            # Alternativa: busca direta (ex.: palavras hifenizadas de outra forma).
            hits = [[quad.rect] for quad in page.search_for(value, quads=True)]
        for rects in hits:
            rects = [rect for rect in rects if not _covered(rect, marked)]
            if not rects:
                continue
            for rect in rects:
                page.add_redact_annot(rect, fill=(1, 1, 1))
                marked.append(rect)
            markers.append((max(rects, key=lambda r: r.width), marker))
    return markers


def _redact_pages(doc: fitz.Document, mapping: dict[str, str], manual_areas=()) -> int:
    """Tarja página a página (cada página é liberada antes da próxima).

    Valores mais longos primeiro: o nome completo é tarjado antes do parcial.
    Áreas desenhadas na revisão viram ``[OCULTO_n]`` (texto e imagem removidos).

    Returns:
        Quantidade de ocorrências tarjadas.
    """
    values = [
        (value, marker)
        for original, marker in sorted(mapping.items(), key=lambda item: -len(item[0]))
        for value in _search_values(original)
    ]
    total = 0
    hidden = 0
    for page in doc:
        markers = _mark_page(page, values)
        for area in manual_areas:
            if area.page == page.number:
                hidden += 1
                rect = fitz.Rect(area.rect) & page.rect
                page.add_redact_annot(rect, fill=(1, 1, 1))
                markers.append((rect, f"[OCULTO_{hidden:03d}]"))
        page.apply_redactions(
            images=fitz.PDF_REDACT_IMAGE_PIXELS,
            graphics=fitz.PDF_REDACT_LINE_ART_NONE,  # preserva bordas de tabelas
        )
        _write_markers(page, markers)
        total += len(markers)
    return total


def _write_markers(page: fitz.Page, markers: list) -> None:
    """Escreve os placeholders de uma vez (uma única fonte por página)."""
    if not markers:
        return
    writer = fitz.TextWriter(page.rect)
    for rect, marker in markers:
        size = _font_size(marker, rect)
        baseline = rect.y0 + (rect.height + size * 0.7) / 2  # centralizado na linha
        writer.append(fitz.Point(rect.x0 + 0.5, baseline), marker, font=MARKER_FONT, fontsize=size)
    writer.write_text(page, color=(0, 0, 0))


def _scrub(doc: fitz.Document) -> None:
    doc.scrub(
        attached_files=True, clean_pages=True, embedded_files=True, hidden_text=True,
        javascript=True, metadata=True, redactions=False, remove_links=True,
        reset_fields=True, reset_responses=True, thumbnails=True, xml_metadata=True,
    )
    doc.set_metadata({})
    doc.del_xml_metadata()


def verify_redaction(pdf_path: Path, mapping: dict[str, str]) -> tuple[list[str], int]:
    """Confere o arquivo final de forma independente.

    Returns:
        (tipos de dado que vazaram, quantidade de placeholders ilegíveis).
    """
    with fitz.open(pdf_path) as doc:
        raw = "\n".join(page.get_text() for page in doc)
        leftovers = [
            key for key, value in doc.metadata.items()
            if value and key not in IGNORED_METADATA
        ]
        has_files = doc.embfile_count() > 0

    # Também confere o texto com hifenização desfeita e com as linhas coladas,
    # para pegar dados partidos no fim da linha.
    texts = (
        _normalize(raw),
        _normalize(re.sub(r"-\s*\n\s*", "", raw)),
        _normalize(_join_broken_lines(raw)),
    )
    leaks = [
        _placeholder_type(marker)
        for original, marker in mapping.items()
        for value in _search_values(original)
        if any(_normalize(value) in text for text in texts)
    ]
    if leftovers:
        leaks.append("METADADOS")
    if has_files:
        leaks.append("ANEXOS")

    missing = sum(1 for marker in set(mapping.values()) if marker.casefold() not in texts[0])
    return leaks, missing


def redact_pdf(source: Path, destination: Path, extra_names=(), manual_areas=()) -> RedactionResult:
    """Gera em ``destination`` uma cópia tarjada de ``source``.

    ``extra_names`` (nomes marcados na revisão) entram como PESSOA no
    mapeamento; ``manual_areas`` (``review.ManualArea``) são tarjadas por inteiro.

    Raises:
        RedactionUnsupportedError: documento que não pode ser tarjado.
        RedactionLeakError: a conferência encontrou dados no arquivo final.
    """
    if source.suffix.lower() != ".pdf":
        raise RedactionUnsupportedError(
            f"Proteção de dados: o formato {source.suffix or '(sem extensão)'} ainda não "
            "pode ser enviado ao MinerU com segurança. Use um PDF digital."
        )

    with fitz.open(source) as doc:
        if not doc.is_pdf:
            raise RedactionUnsupportedError("Proteção de dados: o arquivo não é um PDF válido.")
        if doc.needs_pass:
            raise RedactionUnsupportedError(
                "Proteção de dados: PDF protegido por senha não pode ser tarjado."
            )
        _ensure_digital(doc)
        image_pages = [page.number + 1 for page in doc if page.get_images()]

        anonymizer = Anonymizer()
        anonymizer.anonymize(_detection_text(doc))
        for name in extra_names:
            canonical = " ".join(name.split()).upper()
            if canonical:
                anonymizer._person_placeholder(canonical)
        mapping = anonymizer.mapping

        redactions = _redact_pages(doc, mapping, manual_areas)
        _scrub(doc)
        pages = doc.page_count
        doc.save(destination, garbage=4, deflate=True, clean=True,
                 encryption=fitz.PDF_ENCRYPT_NONE)

    leaks, missing = verify_redaction(destination, mapping)
    if leaks:
        destination.unlink(missing_ok=True)
        counts = ", ".join(f"{count} {kind}" for kind, count in sorted(Counter(leaks).items()))
        raise RedactionLeakError(
            "Proteção de dados: a conferência encontrou dados pessoais no documento "
            f"tarjado ({counts}). O envio ao MinerU foi bloqueado."
        )

    result = RedactionResult(
        pdf_path=destination, mapping=mapping, pages=pages,
        redactions=redactions, missing_placeholders=missing,
        manual_areas=len(manual_areas), image_pages=image_pages,
    )
    logger.info("Tarja concluída: %s", result.summary())
    return result
