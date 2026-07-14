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
        if document.anonymized and document.mapping:
            content = self._apply_anonymization(
                document.content, document.mapping
            )
        else:
            content = document.content

        return self._adapter.save_anonymized(
            content, document.original_path, output_path
        )

    def _apply_anonymization(self, content: str, mapping: dict[str, str]) -> str:
        import re

        for placeholder, original in mapping.items():
            pattern = re.compile(re.escape(original), re.IGNORECASE)
            content = pattern.sub(f"[{placeholder}]", content)

        return content
