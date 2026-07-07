from pathlib import Path

import fitz

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult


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
        pdf = fitz.open(str(file_path))
        texto = ""
        for pagina in pdf:
            texto += pagina.get_text()
        pdf.close()

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={"connector": self.name, "pages": len(pdf)},
        )

    def can_process(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".pdf"

    def disconnect(self) -> None:
        pass
