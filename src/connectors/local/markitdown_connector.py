from pathlib import Path

from markitdown import MarkItDown

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult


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
        resultado = self._md.convert(str(file_path))

        return DocumentResult(
            original_path=file_path,
            content=resultado.text_content,
            metadata={"connector": self.name},
        )

    def can_process(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in {".docx", ".odt", ".txt", ".html", ".htm"}

    def disconnect(self) -> None:
        pass
