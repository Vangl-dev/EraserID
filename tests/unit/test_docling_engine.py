import pytest
from pathlib import Path

from src.engines.docling_engine import DoclingEngine
from src.core.models.document import DocumentResult


class TestDoclingEngine:
    @pytest.fixture
    def engine(self):
        return DoclingEngine()

    def test_name(self, engine):
        assert engine.name == "Docling"

    def test_supported_formats(self, engine):
        assert ".pdf" in engine.supported_formats
        assert ".docx" in engine.supported_formats
        assert ".html" in engine.supported_formats

    def test_can_convert_pdf(self, engine):
        assert engine.can_convert(Path("test.pdf")) is True

    def test_can_convert_docx(self, engine):
        assert engine.can_convert(Path("test.docx")) is True

    def test_cannot_convert_unknown(self, engine):
        assert engine.can_convert(Path("test.xyz")) is False

    def test_connect(self, engine):
        result = engine.connect()
        assert result is True

    def test_disconnect(self, engine):
        engine.connect()
        engine.disconnect()
        assert engine._converter is None

    def test_implements_benchmarkable_protocol(self, engine):
        from src.benchmark.runner import BenchmarkableEngine
        assert isinstance(engine, BenchmarkableEngine)
