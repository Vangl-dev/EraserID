import pytest
from pathlib import Path

from src.exporters.markdown_exporter import MarkdownExporter
from src.core.models.document import DocumentResult


class TestMarkdownExporter:
    @pytest.fixture
    def exporter(self):
        return MarkdownExporter()

    @pytest.fixture
    def document(self):
        return DocumentResult(
            original_path=Path("test.txt"),
            content="# Teste\n\nConteúdo",
        )

    def test_name(self, exporter):
        assert exporter.name == "Markdown"

    def test_output_format(self, exporter):
        assert exporter.output_format == "md"

    def test_export_creates_file(self, exporter, document, tmp_path):
        result = exporter.export(document, tmp_path)
        assert result.exists()
        assert result.suffix == ".md"
        assert result.read_text(encoding="utf-8") == "# Teste\n\nConteúdo"
