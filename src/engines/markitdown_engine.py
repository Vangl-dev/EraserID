from pathlib import Path

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult
from src.connectors.local.markitdown_connector import MarkItDownConnector


class MarkItDownEngine:
    """Motor de conversão DOCX/ODT/TXT/HTML → Markdown via MarkItDown.

    Implementa ConversionEngine encapsulando a lógica de conversão
    do MarkItDown. Mantém compatibilidade com a interface Connector
    existente via delegação.
    """

    def __init__(self):
        self._connector = MarkItDownConnector()

    @property
    def name(self) -> str:
        return "MarkItDown"

    @property
    def supported_formats(self) -> set[str]:
        return {".docx", ".odt", ".txt", ".html", ".htm"}

    @property
    def capabilities(self) -> set[Capability]:
        return self._connector.capabilities

    def convert(self, file_path: Path) -> DocumentResult:
        return self._connector.process(file_path)

    def can_convert(self, file_path: Path) -> bool:
        return self._connector.can_process(file_path)

    def connect(self) -> bool:
        return self._connector.connect()

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        return self._connector.process(file_path, **kwargs)

    def can_process(self, file_path: Path) -> bool:
        return self._connector.can_process(file_path)

    def disconnect(self) -> None:
        self._connector.disconnect()
