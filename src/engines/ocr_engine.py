from pathlib import Path

from src.core.models.document import DocumentResult


class OCREngine:
    """Motor de conversão via OCR (placeholder).

    Futuro motor para PDFs baseados em imagem que não possuem
    camada de texto extraível.

    Engines pretendidos:
    - Tesseract OCR
    - EasyOCR
    - PaddleOCR
    """

    @property
    def name(self) -> str:
        return "OCR"

    @property
    def supported_formats(self) -> set[str]:
        return {".pdf", ".png", ".jpg", ".jpeg", ".tiff"}

    def convert(self, file_path: Path) -> DocumentResult:
        raise NotImplementedError("OCR engine não implementado")

    def can_convert(self, file_path: Path) -> bool:
        return False
