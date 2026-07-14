import time
from pathlib import Path

import fitz

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult, ConversionMetrics
from src.connectors.local.pymupdf_connector import PyMuPDFConnector


class PyMuPDFEngine:
    """Motor de conversão PDF → Markdown via PyMuPDF.

    Implementa ConversionEngine encapsulando a lógica de extração
    de texto do PyMuPDF. Mantém compatibilidade com a interface
    Connector existente via delegação.
    """

    def __init__(self):
        self._connector = PyMuPDFConnector()

    @property
    def name(self) -> str:
        return "PyMuPDF"

    @property
    def supported_formats(self) -> set[str]:
        return {".pdf"}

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
