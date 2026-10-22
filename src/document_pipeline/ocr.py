"""
OCR local de páginas digitalizadas, só para localizar dados pessoais (etapa 7).

Chama o executável do Tesseract diretamente, em dois modos, e junta as
palavras: o modo padrão (psm 3) segue a ordem de leitura, bom para nomes na
qualificação das partes; o modo de texto esparso (psm 11) acha o texto solto
que o primeiro pula, como as linhas de tabelas. Nada sai do computador.
"""

from __future__ import annotations

import csv
import io
import os
import shutil
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import fitz

OCR_LANGUAGE = "por"
OCR_DPI = 200
TESSERACT_TIMEOUT = 180  # segundos por leitura de página
PSM_LAYOUT = 3   # segmentação automática, ordem de leitura
PSM_SPARSE = 11  # texto esparso: acha o que a primeira leitura pulou
_SPARSE_BLOCK_OFFSET = 100_000  # separa os blocos da segunda leitura

_WINDOWS_PATHS = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
)


@dataclass(frozen=True)
class OcrWord:
    """Palavra lida por OCR, em coordenadas da página do PDF (pontos)."""

    rect: fitz.Rect
    text: str
    block: int
    line: int

    def as_pymupdf_word(self, number: int) -> tuple:
        """Mesmo formato de ``page.get_text("words")``."""
        return (*self.rect, self.text, self.block, self.line, number)


def find_tesseract() -> str | None:
    found = shutil.which("tesseract")
    if found:
        return found
    if os.name == "nt":
        return next((path for path in _WINDOWS_PATHS if Path(path).is_file()), None)
    return None


@lru_cache(maxsize=1)
def ocr_available() -> bool:
    """Se o Tesseract está instalado e tem o idioma português."""
    tesseract = find_tesseract()
    if not tesseract:
        return False
    try:
        listed = subprocess.run([tesseract, "--list-langs"], capture_output=True, text=True,
                                timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return OCR_LANGUAGE in listed.stdout.split()


def _read(image_png: bytes, psm: int) -> list[dict]:
    """Uma leitura do Tesseract, em TSV (uma linha por palavra, com a caixa)."""
    completed = subprocess.run(
        [find_tesseract(), "stdin", "stdout", "-l", OCR_LANGUAGE, "--psm", str(psm), "tsv"],
        input=image_png, capture_output=True, timeout=TESSERACT_TIMEOUT, check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"Tesseract falhou (código {completed.returncode})")
    rows = csv.DictReader(io.StringIO(completed.stdout.decode("utf-8", errors="replace")),
                          delimiter="\t", quoting=csv.QUOTE_NONE)
    return [row for row in rows if row.get("level") == "5" and (row.get("text") or "").strip()]


def _overlap(a: fitz.Rect, b: fitz.Rect) -> float:
    smaller = min(abs(a), abs(b))
    return abs(a & b) / smaller if smaller else 0.0


def ocr_page(page: fitz.Page, dpi: int = OCR_DPI) -> list[OcrWord]:
    """Palavras da página, das duas leituras, sem repetir a mesma palavra."""
    zoom = dpi / 72
    to_page = ~fitz.Matrix(zoom, zoom)
    image = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).tobytes("png")

    words: list[OcrWord] = []
    for psm, block_offset in ((PSM_LAYOUT, 0), (PSM_SPARSE, _SPARSE_BLOCK_OFFSET)):
        for row in _read(image, psm):
            left, top = int(row["left"]), int(row["top"])
            rect = fitz.Rect(left, top, left + int(row["width"]), top + int(row["height"])) * to_page
            if page.rotation:
                rect = rect * page.derotation_matrix
            text = row["text"].strip()
            if block_offset and any(_overlap(rect, w.rect) > 0.5 and w.text == text for w in words):
                continue  # a primeira leitura já tem esta palavra
            block = int(row["block_num"]) * 1000 + int(row["par_num"]) + block_offset
            words.append(OcrWord(rect, text, block, int(row["line_num"])))
    return words


def ocr_paragraphs(words: list[OcrWord]) -> list[str]:
    """Texto por parágrafo, na ordem em que as leituras o encontraram."""
    paragraphs: dict[int, list[str]] = {}
    for word in words:
        paragraphs.setdefault(word.block, []).append(word.text)
    return [" ".join(texts) for texts in paragraphs.values()]
