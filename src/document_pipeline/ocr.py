"""
OCR local de páginas digitalizadas, só para localizar dados pessoais (etapa 7).

Chama o executável do Tesseract diretamente, em dois modos, e junta as
palavras: o modo padrão (psm 3) segue a ordem de leitura, bom para nomes na
qualificação das partes; o modo de texto esparso (psm 11) acha o texto solto
que o primeiro pula, como as linhas de tabelas. Nada sai do computador.

Só a imagem é lida: o texto digital da página é tirado de uma cópia antes da
leitura (ele é tarjado pela posição exata das letras), e imagem sem tinta, como
um timbre claro, nem passa pelo Tesseract. As páginas são lidas em paralelo.
"""

from __future__ import annotations

import csv
import io
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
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
# Fração mínima de pixels escuros para haver o que ler na imagem.
MIN_INK_RATIO = 0.0005
INK_THRESHOLD = 160  # 0 = preto, 255 = branco
MAX_PARALLEL = max(1, min(4, (os.cpu_count() or 2) // 2))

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
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},  # uma página por núcleo, em paralelo
    )
    if completed.returncode != 0:
        raise RuntimeError(f"Tesseract falhou (código {completed.returncode})")
    rows = csv.DictReader(io.StringIO(completed.stdout.decode("utf-8", errors="replace")),
                          delimiter="\t", quoting=csv.QUOTE_NONE)
    return [row for row in rows if row.get("level") == "5" and (row.get("text") or "").strip()]


def _overlap(a: fitz.Rect, b: fitz.Rect) -> float:
    smaller = min(abs(a), abs(b))
    return abs(a & b) / smaller if smaller else 0.0


@dataclass(frozen=True)
class _PageImage:
    png: bytes | None  # None: imagem sem tinta, nada a ler
    zoom: float
    derotation: fitz.Matrix | None


def _image_only(page: fitz.Page, dpi: int) -> _PageImage:
    """Renderiza só as imagens da página: o texto digital é tirado de uma cópia."""
    zoom = dpi / 72
    with fitz.open() as copy:
        copy.insert_pdf(page.parent, from_page=page.number, to_page=page.number)
        clean = copy[0]
        if clean.get_text().strip():
            clean.add_redact_annot(clean.rect, fill=False)
            clean.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                                   graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                                   text=fitz.PDF_REDACT_TEXT_REMOVE)
        pixmap = clean.get_pixmap(matrix=fitz.Matrix(zoom, zoom), colorspace=fitz.csGRAY,
                                  alpha=False)
    samples = pixmap.samples
    dark = sum(1 for value in samples[::7] if value < INK_THRESHOLD) * 7
    png = pixmap.tobytes("png") if dark / max(len(samples), 1) >= MIN_INK_RATIO else None
    return _PageImage(png, zoom, page.derotation_matrix if page.rotation else None)


def _words(image: _PageImage) -> list[OcrWord]:
    """As duas leituras do Tesseract, sem repetir a mesma palavra. Sem PyMuPDF de página."""
    if image.png is None:
        return []
    to_page = ~fitz.Matrix(image.zoom, image.zoom)
    words: list[OcrWord] = []
    for psm, block_offset in ((PSM_LAYOUT, 0), (PSM_SPARSE, _SPARSE_BLOCK_OFFSET)):
        for row in _read(image.png, psm):
            left, top = int(row["left"]), int(row["top"])
            rect = fitz.Rect(left, top, left + int(row["width"]), top + int(row["height"])) * to_page
            if image.derotation is not None:
                rect = rect * image.derotation
            text = row["text"].strip()
            if block_offset and any(_overlap(rect, w.rect) > 0.5 and w.text == text for w in words):
                continue  # a primeira leitura já tem esta palavra
            block = int(row["block_num"]) * 1000 + int(row["par_num"]) + block_offset
            words.append(OcrWord(rect, text, block, int(row["line_num"])))
    return words


def ocr_page(page: fitz.Page, dpi: int = OCR_DPI) -> list[OcrWord]:
    """Palavras que estão só na imagem da página (o texto digital fica de fora)."""
    return _words(_image_only(page, dpi))


def ocr_pages(pages: list, progress=None, stage: str = "ocr", dpi: int = OCR_DPI) -> dict:
    """Lê várias páginas: renderiza uma a uma e roda o Tesseract em paralelo.

    Returns:
        {índice da página: palavras}.
    """
    images = {page.number: _image_only(page, dpi) for page in pages}
    results: dict[int, list[OcrWord]] = {}
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL) as pool:
        futures = {number: pool.submit(_words, image) for number, image in images.items()}
        for count, (number, future) in enumerate(futures.items(), 1):
            results[number] = future.result()
            if progress:
                progress(stage, {"current": count, "total": len(futures)})
    return results


def ocr_paragraphs(words: list[OcrWord]) -> list[str]:
    """Texto por parágrafo, na ordem em que as leituras o encontraram."""
    paragraphs: dict[int, list[str]] = {}
    for word in words:
        paragraphs.setdefault(word.block, []).append(word.text)
    return [" ".join(texts) for texts in paragraphs.values()]
