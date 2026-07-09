import time
from pathlib import Path

import fitz

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult, ConversionMetrics


class PyMuPDFConnector:
    @property
    def name(self) -> str:
        return "PyMuPDF"

    @property
    def capabilities(self) -> set[Capability]:
        return {Capability.PDF, Capability.TEXT_EXTRACTION, Capability.MARKDOWN}

    def connect(self) -> bool:
        return True

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        start_time = time.time()

        pdf = fitz.open(str(file_path))
        pages_detected = len(pdf)
        texto = ""
        pages_with_text = 0

        for pagina in pdf:
            page_text = pagina.get_text()
            if page_text.strip():
                pages_with_text += 1
            texto += page_text

        pdf.close()

        processing_time = time.time() - start_time

        lines = texto.count("\n") + (1 if texto and not texto.endswith("\n") else 0)
        words = len(texto.split()) if texto.strip() else 0

        metrics = ConversionMetrics(
            pages_detected=pages_detected,
            pages_processed=pages_with_text,
            characters_extracted=len(texto),
            lines=lines,
            words=words,
            processing_time=processing_time,
            method_used=self.name,
        )

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={"connector": self.name, "pages": pages_detected},
            metrics=metrics,
        )

    def can_process(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".pdf"

    def disconnect(self) -> None:
        pass
