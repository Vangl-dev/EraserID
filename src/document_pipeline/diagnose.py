"""
Diagnóstico de tarja que falhou, sem expor dados pessoais.

Quando a conferência bloqueia o envio, este relatório mostra *por que* a tarja
não pegou cada dado, sem mostrar o dado: o trecho vem mascarado (letras viram
"x"/"X" e dígitos viram "9"), com página, fonte, tipo de texto e o que a busca
da tarja encontrou. O usuário pode copiar o relatório para quem for corrigir.
"""

from __future__ import annotations

import re
import tempfile
from collections import Counter
from pathlib import Path

import fitz

from src.document_pipeline import redact as R

_PLACEHOLDER = re.compile(r"\[[A-Z]+_\d+\]")
MAX_LEAKS = 30
CONTEXT_CHARS = 40


def _mask_plain(text: str) -> str:
    return "".join("9" if c.isdigit() else ("X" if c.isupper() else "x") if c.isalpha() else c
                   for c in text)


def mask(text: str) -> str:
    """Troca letras e dígitos, mantém pontuação, espaços e placeholders."""
    parts, position = [], 0
    for match in _PLACEHOLDER.finditer(text):
        parts += [_mask_plain(text[position:match.start()]), match.group()]
        position = match.end()
    parts.append(_mask_plain(text[position:]))
    return "".join(parts)


def _final_text(page: fitz.Page, ocr: bool) -> str:
    raw = page.get_text()
    if ocr:
        raw += "\n" + "\n".join(R._clean_ocr(t) for t in R.ocr_paragraphs(R.ocr_page(page)))
    return raw


def _find(raw: str, value: str) -> tuple[str, int] | None:
    """Onde o valor aparece no texto final, nas mesmas formas que a conferência usa."""
    norm = R._normalize(value)
    for text in (R._normalize(raw), R._normalize(R._join_broken_lines(raw))):
        if (index := text.find(norm)) >= 0:
            return text, index
    folded, target = R.fold_for_search(R._normalize(raw)), R.fold_for_search(norm)
    if (index := folded.find(target)) >= 0:
        return folded, index
    return None


def _fonts(page: fitz.Page, token: str) -> list[dict]:
    """Fonte e tipo dos trechos do PDF final que ainda contêm o dado."""
    wanted = R.fold_for_search(token)
    found = []
    for span in page.get_texttrace():
        text = "".join(chr(char[0]) for char in span["chars"])
        if wanted and wanted in R.fold_for_search(text):
            info = {"font": span["font"], "size": round(span["size"], 1),
                    "type": {0: "preenchido", 1: "contorno", 2: "preenchido+contorno",
                             3: "invisível"}.get(span["type"], span["type"]),
                    "opacity": span["opacity"]}
            if info not in found:
                found.append(info)
    return found


def _words_near(index, token: str) -> list[str]:
    wanted = R.fold_for_search(token)[:6]
    for position, word in enumerate(index.words):
        if wanted and wanted in R.fold_for_search(word[4]):
            window = index.words[max(0, position - 2):position + 4]
            return [f"{mask(w[4])} (bloco {w[5]}, linha {w[6]})" for w in window]
    return []


def diagnose_pdf(source: Path) -> dict:
    """Tarja ``source`` numa pasta temporária e explica o que sobrou."""
    with tempfile.TemporaryDirectory(prefix="eraserid-diag-") as workdir:
        destination = Path(workdir) / "tarjado.pdf"
        done = R._redact_file(source, destination)
        mapping, ocr_pages = done["mapping"], done["ocr_pages"]
        leaks = []
        with fitz.open(destination) as final, fitz.open(source) as original:
            texts = [_final_text(page, page.number in ocr_pages) for page in final]
            for value_original, marker in mapping.items():
                for value in R._search_values(value_original):
                    for number, raw in enumerate(texts):
                        hit = _find(raw, value)
                        if hit is None or len(leaks) >= MAX_LEAKS:
                            continue
                        text, at = hit
                        size = len(R._normalize(value))
                        page = original[number]
                        index = R._PageWords.build(page)
                        ocr_words = done["ocr_words"].get(number)
                        ocr_index = R._PageWords.build(page, ocr_words) if ocr_words is not None else None
                        token = value.split()[0]
                        leaks.append({
                            "type": R._placeholder_type(marker),
                            "page": number + 1,
                            "ocr": number in ocr_pages,
                            "rotation": page.rotation,
                            "value_shape": mask(value),
                            "context": mask(text[max(0, at - CONTEXT_CHARS):at + size + CONTEXT_CHARS]),
                            "word_hits": len(R._find_word_hits(index, value)),
                            "ocr_word_hits": (len(R._find_word_hits(ocr_index, value))
                                              if ocr_index is not None else None),
                            "search_hits": len(page.search_for(value)),
                            "words_near": _words_near(index, token),
                            "ocr_words_near": _words_near(ocr_index, token) if ocr_index else [],
                            "fonts": _fonts(final[number], token),
                        })
            rotated = [page.number + 1 for page in original if page.rotation]
    detected = Counter(R._placeholder_type(m) for m in set(mapping.values()))
    return {
        "pages": done["page_count"],
        "ocr_pages": [index + 1 for index in ocr_pages],
        "rotated_pages": rotated,
        "redactions": done["redactions"],
        "detected": dict(sorted(detected.items())),
        "leaks": leaks,
    }
