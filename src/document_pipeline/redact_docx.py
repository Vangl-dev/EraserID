"""
Tarja de dados pessoais direto no DOCX, antes do envio ao MinerU (etapa 8).

Responsabilidade exclusiva:
- Detectar dados no texto do DOCX (corpo, cabeçalhos, rodapés, notas)
- Trocar cada dado pelo placeholder, mesmo partido entre trechos de formatação
- Remover o que esconde dados: alterações controladas (texto excluído e autor),
  comentários, metadados, imagens (assinaturas, digitalizações), links mailto
- Conferir o pacote inteiro e bloquear o envio se algum dado restar

As imagens são removidas porque não há como revisá-las sem as páginas.
"""

from __future__ import annotations

import html
import posixpath
import re
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from lxml import etree

from src.document_pipeline.anonymize import Anonymizer
from src.document_pipeline.redact import (
    PLACEHOLDER_RE,
    RedactionLeakError,
    RedactionUnsupportedError,
    _normalize,
    _placeholder_type,
    _search_values,
    fold_for_search,
)
from src.document_pipeline.utils import logger

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
_W = f"{{{W}}}"

TEXT_PARTS = re.compile(r"^word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$")
REMOVED_PARTS = re.compile(
    r"^(word/comments[A-Za-z]*\.xml|word/people\.xml|docProps/custom\.xml|word/media/.+|customXml/.+)$"
)
# Elementos de metadados que guardam nome de pessoa ou do documento.
CORE_FIELDS = {"creator", "lastModifiedBy", "title", "subject", "keywords", "description",
               "category", "contentStatus", "identifier"}
APP_FIELDS = {"Company", "Manager"}
_SEPARATORS = {f"{_W}br", f"{_W}tab", f"{_W}cr"}


@dataclass
class DocxRedactionResult:
    """Resultado da tarja do DOCX. ``mapping`` contém dados pessoais: uso local."""

    path: Path
    mapping: dict[str, str] = field(default_factory=dict)
    redactions: int = 0
    images_removed: int = 0

    def summary(self) -> dict:
        """Resumo sem dados pessoais, seguro para metadados e logs."""
        by_type = Counter(_placeholder_type(p) for p in set(self.mapping.values()))
        return {"detected": len(self.mapping), "redactions": self.redactions,
                "images_removed": self.images_removed, "by_type": dict(sorted(by_type.items()))}


# --- leitura ------------------------------------------------------------------


def _paragraph_runs(paragraph) -> list:
    """Trechos de texto do parágrafo, na ordem: (elemento w:t ou None, texto).

    Quebras e tabulações viram espaço (None: não são reescritas). Parágrafos
    aninhados (caixas de texto) ficam de fora: são lidos como parágrafos próprios.
    """
    pieces = []
    for element in paragraph.iter(f"{_W}t", *_SEPARATORS):
        owner = next(element.iterancestors(f"{_W}p"), None)
        if owner is not paragraph:
            continue
        if element.tag == f"{_W}t":
            pieces.append((element, element.text or ""))
        else:
            pieces.append((None, " "))
    return pieces


def _paragraph_text(paragraph) -> str:
    return "".join(text for _, text in _paragraph_runs(paragraph))


def _text_parts(names: list[str]) -> list[str]:
    """Corpo primeiro, depois cabeçalhos, rodapés e notas."""
    return sorted((name for name in names if TEXT_PARTS.match(name)),
                  key=lambda name: (name != "word/document.xml", name))


def docx_text(path: Path) -> str:
    """Texto visível do DOCX (um parágrafo por linha), para revisão e testes."""
    with zipfile.ZipFile(path) as package:
        lines = []
        for name in _text_parts(package.namelist()):
            root = etree.fromstring(package.read(name))
            for paragraph in root.iter(f"{_W}p"):
                if next(paragraph.iterancestors(f"{_W}del"), None) is not None:
                    continue
                text = " ".join(_paragraph_text(paragraph).split())
                if text:
                    lines.append(text)
    return "\n".join(lines)


# --- limpeza estrutural -------------------------------------------------------


def _accept_revisions(root) -> None:
    """Aceita as alterações controladas: o texto excluído e o autor saem do arquivo."""
    for tag in ("del", "moveFrom", "rPrChange", "pPrChange", "sectPrChange", "tblPrChange",
                "trPrChange", "tcPrChange", "numberingChange"):
        for element in list(root.iter(f"{_W}{tag}")):
            element.getparent().remove(element)
    for tag in ("ins", "moveTo"):
        for element in list(root.iter(f"{_W}{tag}")):
            parent = element.getparent()
            index = parent.index(element)
            for child in list(element):
                parent.insert(index, child)
                index += 1
            parent.remove(element)
    for tag in ("commentRangeStart", "commentRangeEnd", "commentReference",
                "moveFromRangeStart", "moveFromRangeEnd", "moveToRangeStart", "moveToRangeEnd"):
        for element in list(root.iter(f"{_W}{tag}")):
            element.getparent().remove(element)
    for element in root.iter():
        element.attrib.pop(f"{_W}author", None)


def _remove_images(root, counter: list[int]) -> None:
    """Imagens, caixas de texto e objetos viram ``[IMAGEM_n]``."""
    for tag in ("drawing", "pict", "object"):
        for element in list(root.iter(f"{_W}{tag}")):
            counter[0] += 1
            marker = etree.Element(f"{_W}t")
            marker.text = f"[IMAGEM_{counter[0]:03d}]"
            element.getparent().replace(element, marker)


# --- substituição -------------------------------------------------------------


def _value_pattern(value: str) -> re.Pattern:
    tokens = value.split()
    return re.compile(r"(?<!\w)" + r"\s+".join(map(re.escape, tokens)) + r"(?!\w)", re.IGNORECASE)


def _replace_in_paragraph(paragraph, patterns: list[tuple[re.Pattern, str]]) -> int:
    pieces = _paragraph_runs(paragraph)
    text = "".join(piece for _, piece in pieces)
    spans: list[tuple[int, int, str]] = []
    for pattern, marker in patterns:
        for match in pattern.finditer(text):
            start, end = match.span()
            if not any(start < e and s < end for s, e, _ in spans):
                spans.append((start, end, marker))
    if not spans:
        return 0
    spans.sort()
    position = 0
    for element, piece in pieces:
        begin, finish = position, position + len(piece)
        position = finish
        if element is None:
            continue
        new, cursor = [], begin
        for start, end, marker in spans:
            if end <= begin or start >= finish:
                continue
            new.append(text[cursor:max(start, begin)])
            if begin <= start < finish:
                new.append(marker)  # o placeholder fica no trecho onde o dado começa
            cursor = min(end, finish)
        new.append(text[cursor:finish])
        replaced = "".join(new)
        if replaced != piece:
            element.text = replaced
            element.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return len(spans)


def _replace_in_paragraphs(roots: dict, mapping: dict[str, str]) -> int:
    patterns = [
        (_value_pattern(value), marker)
        for original, marker in sorted(mapping.items(), key=lambda item: -len(item[0]))
        for value in _search_values(original)
    ]
    total = 0
    for root in roots.values():
        for paragraph in root.iter(f"{_W}p"):
            total += _replace_in_paragraph(paragraph, patterns)
        for instruction in root.iter(f"{_W}instrText"):  # códigos de campo (ex.: HYPERLINK)
            for pattern, marker in patterns:
                instruction.text = pattern.sub(marker, instruction.text or "")
    return total


# --- metadados, partes e relações ----------------------------------------------


def _clear_properties(xml: bytes, fields: set[str]) -> bytes:
    root = etree.fromstring(xml)
    for element in root.iter():
        if etree.QName(element).localname in fields:
            element.text = ""
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _clean_relationships(name: str, xml: bytes, removed: set[str], values: list[str]) -> bytes:
    root = etree.fromstring(xml)
    base = posixpath.dirname(posixpath.dirname(name))  # word/_rels/x.rels -> word
    for relation in list(root.iter(f"{{{REL}}}Relationship")):
        target = relation.get("Target", "")
        if relation.get("TargetMode") == "External":
            folded = fold_for_search(target)
            if target.lower().startswith("mailto:") or any(fold_for_search(v) in folded for v in values):
                relation.set("Target", "#")
            continue
        resolved = posixpath.normpath(posixpath.join(base, target)).lstrip("/")
        if resolved in removed:
            root.remove(relation)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _clean_content_types(xml: bytes, removed: set[str]) -> bytes:
    root = etree.fromstring(xml)
    for override in list(root.iter(f"{{{CT}}}Override")):
        if override.get("PartName", "").lstrip("/") in removed:
            root.remove(override)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


# --- conferência --------------------------------------------------------------


def verify_docx(path: Path, mapping: dict[str, str]) -> list[str]:
    """Procura cada dado em todo o pacote: texto, atributos, relações, metadados."""
    with zipfile.ZipFile(path) as package:
        raw = " ".join(
            html.unescape(package.read(name).decode("utf-8", errors="replace"))
            for name in package.namelist() if name.endswith((".xml", ".rels"))
        )
    texts = [_normalize(raw), _normalize(re.sub(r"<[^>]+>", " ", raw)), _normalize(docx_text(path))]
    texts.append(fold_for_search(" ".join(texts)))
    return [
        _placeholder_type(marker)
        for original, marker in mapping.items()
        for value in _search_values(original)
        if any(_normalize(value) in text for text in texts[:3])
        or fold_for_search(_normalize(value)) in texts[3]
    ]


# --- tarja --------------------------------------------------------------------


def redact_docx(source: Path, destination: Path, extra_names=()) -> DocxRedactionResult:
    """Gera em ``destination`` uma cópia tarjada de ``source`` (DOCX).

    Raises:
        RedactionUnsupportedError: arquivo que não é DOCX válido.
        RedactionLeakError: a conferência encontrou dados na cópia.
    """
    if not zipfile.is_zipfile(source):
        raise RedactionUnsupportedError("Proteção de dados: o arquivo não é um DOCX válido.")
    with zipfile.ZipFile(source) as package:
        names = package.namelist()
        if "word/document.xml" not in names:
            raise RedactionUnsupportedError("Proteção de dados: o arquivo não é um DOCX válido.")
        contents = {name: package.read(name) for name in names}

    removed = {name for name in names if REMOVED_PARTS.match(name)}
    roots = {name: etree.fromstring(contents[name]) for name in _text_parts(names)}
    images = [0]
    for root in roots.values():
        _accept_revisions(root)
        _remove_images(root, images)

    anonymizer = Anonymizer()
    anonymizer.anonymize("\n".join(
        " ".join(_paragraph_text(paragraph).split())
        for root in roots.values() for paragraph in root.iter(f"{_W}p")
    ))
    for name in extra_names:
        canonical = " ".join(name.split()).upper()
        if canonical:
            anonymizer._person_placeholder(canonical)
    mapping = anonymizer.mapping
    redactions = _replace_in_paragraphs(roots, mapping)
    values = [value for original in mapping for value in _search_values(original)]

    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as output:
        for name in names:
            if name in removed:
                continue
            data = contents[name]
            if name in roots:
                data = etree.tostring(roots[name], xml_declaration=True, encoding="UTF-8",
                                      standalone=True)
            elif name == "docProps/core.xml":
                data = _clear_properties(data, CORE_FIELDS)
            elif name == "docProps/app.xml":
                data = _clear_properties(data, APP_FIELDS)
            elif name.endswith(".rels"):
                data = _clean_relationships(name, data, removed, values)
            elif name == "[Content_Types].xml":
                data = _clean_content_types(data, removed)
            output.writestr(name, data)

    leaks = verify_docx(destination, mapping)
    if leaks:
        destination.unlink(missing_ok=True)
        counts = ", ".join(f"{count} {kind}" for kind, count in sorted(Counter(leaks).items()))
        raise RedactionLeakError(
            "Proteção de dados: a conferência encontrou dados pessoais no DOCX tarjado "
            f"({counts}). O envio ao MinerU foi bloqueado."
        )

    result = DocxRedactionResult(destination, mapping, redactions, images[0])
    logger.info("Tarja do DOCX concluída: %s", result.summary())
    return result
