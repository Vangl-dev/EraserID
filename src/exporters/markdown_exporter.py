from pathlib import Path

from src.core.models.document import DocumentResult
from src.adapters.markdown_adapter import MarkdownAdapter


class MarkdownExporter:
    def __init__(self):
        self._adapter = MarkdownAdapter()

    @property
    def name(self) -> str:
        return "Markdown"

    @property
    def output_format(self) -> str:
        return "md"

    def export(self, document: DocumentResult, output_path: Path) -> Path:
        return self._adapter.save(
            document.content, document.original_path, output_path
        )


class AnonymizedMarkdownExporter:
    def __init__(self):
        self._adapter = MarkdownAdapter()

    @property
    def name(self) -> str:
        return "AnonymizedMarkdown"

    @property
    def output_format(self) -> str:
        return "md"

    def export(self, document: DocumentResult, output_path: Path) -> Path:
        return self._adapter.save_anonymized(
            document.content, document.original_path, output_path
        )
