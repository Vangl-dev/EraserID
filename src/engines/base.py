from typing import Protocol, runtime_checkable
from pathlib import Path

from src.core.models.document import DocumentResult


@runtime_checkable
class ConversionEngine(Protocol):
    """Motor de conversão de documentos para Markdown.

    Cada implementação encapsula uma dependência tecnológica específica
    (PyMuPDF, MarkItDown, Tesseract, MinerU, etc.) e é responsável por
    extrair texto de um formato de entrada e produzir Markdown.

    A Pipeline jamais deve conhecer implementações concretas — apenas
    esta interface.
    """

    @property
    def name(self) -> str:
        """Nome identificador do motor (ex: 'PyMuPDF', 'Tesseract')."""
        ...

    @property
    def supported_formats(self) -> set[str]:
        """Extensões de arquivo suportadas (ex: {'.pdf', '.docx'})."""
        ...

    def convert(self, file_path: Path) -> DocumentResult:
        """Converte um documento para Markdown.

        Args:
            file_path: Caminho do arquivo de entrada.

        Returns:
            DocumentResult com o conteúdo Markdown em `content`.
        """
        ...

    def can_convert(self, file_path: Path) -> bool:
        """Verifica se este motor pode processar o arquivo.

        Args:
            file_path: Caminho do arquivo a verificar.

        Returns:
            True se o motor suporta o formato do arquivo.
        """
        ...
