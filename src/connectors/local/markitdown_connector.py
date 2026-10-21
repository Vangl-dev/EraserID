import time
from pathlib import Path

from markitdown import MarkItDown

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult, ConversionMetrics


class MarkItDownConnector:
    def __init__(self):
        self._md = MarkItDown()

    @property
    def name(self) -> str:
        return "MarkItDown"

    @property
    def capabilities(self) -> set[Capability]:
        return {
            Capability.DOCX,
            Capability.ODT,
            Capability.TXT,
            Capability.HTML,
            Capability.MARKDOWN,
            Capability.TEXT_EXTRACTION,
        }

    def connect(self) -> bool:
        return True

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        start_time = time.time()

        resultado = self._md.convert(str(file_path))
        content = resultado.text_content

        processing_time = time.time() - start_time

        lines = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
        words = len(content.split()) if content.strip() else 0

        metrics = ConversionMetrics(
            pages_detected=1,
            pages_processed=1 if content.strip() else 0,
            characters_extracted=len(content),
            lines=lines,
            words=words,
            processing_time=processing_time,
            method_used=self.name,
        )

        return DocumentResult(
            original_path=file_path,
            content=content,
            metadata={"connector": self.name},
            metrics=metrics,
        )

    def can_process(self, file_path: Path) -> bool:
        # ODT não entra: o MarkItDown não tem conversor para ele (BUG-013).
        return file_path.suffix.lower() in {".docx", ".txt", ".html", ".htm"}

    def disconnect(self) -> None:
        pass
