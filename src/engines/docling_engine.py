import time
from pathlib import Path

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult, ConversionMetrics


class DoclingEngine:
    """Motor de conversão via Docling (IBM Research).

    Implementa ConversionEngine para validação da arquitetura
    de múltiplos motores. Docling é um parser avançado de documentos
    com suporte a PDF, DOCX, PPTX, XLSX, HTML, EPUB, e mais.
    """

    def __init__(self):
        self._converter = None

    @property
    def name(self) -> str:
        return "Docling"

    @property
    def supported_formats(self) -> set[str]:
        return {".pdf", ".docx", ".pptx", ".xlsx", ".html", ".epub", ".txt"}

    @property
    def capabilities(self) -> set[Capability]:
        return {
            Capability.PDF,
            Capability.DOCX,
            Capability.HTML,
            Capability.MARKDOWN,
            Capability.TEXT_EXTRACTION,
        }

    def connect(self) -> bool:
        try:
            from docling.document_converter import DocumentConverter
            self._converter = DocumentConverter()
            return True
        except ImportError:
            return False

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        start_time = time.time()

        result = self._converter.convert(str(file_path))
        content = result.document.export_to_markdown()

        processing_time = time.time() - start_time

        lines = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
        words = len(content.split()) if content.strip() else 0

        pages_detected = 1
        if hasattr(result.document, "pages"):
            pages_detected = len(result.document.pages) if result.document.pages else 1

        metrics = ConversionMetrics(
            pages_detected=pages_detected,
            pages_processed=pages_detected if content.strip() else 0,
            characters_extracted=len(content),
            lines=lines,
            words=words,
            processing_time=processing_time,
            method_used=self.name,
        )

        return DocumentResult(
            original_path=file_path,
            content=content,
            metadata={"connector": self.name, "pages": pages_detected},
            metrics=metrics,
        )

    def can_process(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_formats

    def can_convert(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_formats

    def disconnect(self) -> None:
        self._converter = None
