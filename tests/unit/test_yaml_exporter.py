import pytest
from pathlib import Path

from src.exporters.yaml_exporter import YAMLExporter
from src.core.models.document import DocumentResult


class TestYAMLExporter:
    @pytest.fixture
    def exporter(self):
        return YAMLExporter()

    @pytest.fixture
    def document_with_mapping(self):
        return DocumentResult(
            original_path=Path("test.txt"),
            content="[CPF_001] é um documento",
            anonymized=True,
            mapping={"CPF_001": "123.456.789-00"},
        )

    def test_name(self, exporter):
        assert exporter.name == "YAML"

    def test_output_format(self, exporter):
        assert exporter.output_format == "yml"

    def test_export_creates_file(self, exporter, document_with_mapping, tmp_path):
        result = exporter.export(document_with_mapping, tmp_path)
        assert result.exists()
        assert result.suffix == ".yml"

    def test_export_raises_without_mapping(self, exporter, tmp_path):
        doc = DocumentResult(
            original_path=Path("test.txt"),
            content="sem mapeamento",
        )
        with pytest.raises(ValueError):
            exporter.export(doc, tmp_path)
