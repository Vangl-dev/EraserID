import pytest
from pathlib import Path

from src.engines.base import ConversionEngine
from src.engines.pymupdf_engine import PyMuPDFEngine
from src.engines.markitdown_engine import MarkItDownEngine
from src.engines.mineru_engine import MinerUEngine
from src.engines.ocr_engine import OCREngine
from src.registries.engine_registry import EngineRegistry


class TestConversionEngineProtocol:
    def test_pymupdf_implements_protocol(self):
        engine = PyMuPDFEngine()
        assert isinstance(engine, ConversionEngine)

    def test_markitdown_implements_protocol(self):
        engine = MarkItDownEngine()
        assert isinstance(engine, ConversionEngine)


class TestPyMuPDFEngine:
    @pytest.fixture
    def engine(self):
        return PyMuPDFEngine()

    def test_name(self, engine):
        assert engine.name == "PyMuPDF"

    def test_supported_formats(self, engine):
        assert ".pdf" in engine.supported_formats

    def test_can_convert_pdf(self, engine):
        assert engine.can_convert(Path("test.pdf")) is True

    def test_cannot_convert_docx(self, engine):
        assert engine.can_convert(Path("test.docx")) is False

    def test_connect(self, engine):
        assert engine.connect() is True

    def test_disconnect(self, engine):
        engine.disconnect()

    def test_capabilities_include_pdf(self, engine):
        from src.core.capabilities import Capability
        assert Capability.PDF in engine.capabilities

    def test_capabilities_include_markdown(self, engine):
        from src.core.capabilities import Capability
        assert Capability.MARKDOWN in engine.capabilities


class TestMarkItDownEngine:
    @pytest.fixture
    def engine(self):
        return MarkItDownEngine()

    def test_name(self, engine):
        assert engine.name == "MarkItDown"

    def test_supported_formats(self, engine):
        assert ".docx" in engine.supported_formats
        assert ".odt" in engine.supported_formats
        assert ".txt" in engine.supported_formats
        assert ".html" in engine.supported_formats

    def test_can_convert_docx(self, engine):
        assert engine.can_convert(Path("test.docx")) is True

    def test_can_convert_odt(self, engine):
        assert engine.can_convert(Path("test.odt")) is True

    def test_can_convert_txt(self, engine):
        assert engine.can_convert(Path("test.txt")) is True

    def test_can_convert_html(self, engine):
        assert engine.can_convert(Path("test.html")) is True

    def test_cannot_convert_pdf(self, engine):
        assert engine.can_convert(Path("test.pdf")) is False

    def test_connect(self, engine):
        assert engine.connect() is True

    def test_disconnect(self, engine):
        engine.disconnect()

    def test_capabilities_include_docx(self, engine):
        from src.core.capabilities import Capability
        assert Capability.DOCX in engine.capabilities

    def test_capabilities_include_markdown(self, engine):
        from src.core.capabilities import Capability
        assert Capability.MARKDOWN in engine.capabilities


class TestMinerUEngine:
    def test_name(self):
        engine = MinerUEngine()
        assert engine.name == "MinerU"

    def test_supported_formats(self):
        engine = MinerUEngine()
        assert ".pdf" in engine.supported_formats

    def test_can_convert_pdf(self):
        engine = MinerUEngine()
        assert engine.can_convert(Path("test.pdf")) is True

    def test_convert_validates_missing_file_before_api_call(self):
        engine = MinerUEngine()
        with pytest.raises(FileNotFoundError):
            engine.convert(Path("test.pdf"))


class TestOCREngine:
    def test_name(self):
        engine = OCREngine()
        assert engine.name == "OCR"

    def test_supported_formats(self):
        engine = OCREngine()
        assert ".pdf" in engine.supported_formats
        assert ".png" in engine.supported_formats
        assert ".jpg" in engine.supported_formats

    def test_can_convert_returns_false(self):
        engine = OCREngine()
        assert engine.can_convert(Path("test.pdf")) is False

    def test_convert_raises_not_implemented(self):
        engine = OCREngine()
        with pytest.raises(NotImplementedError):
            engine.convert(Path("test.pdf"))


class TestEngineRegistry:
    @pytest.fixture
    def registry(self):
        return EngineRegistry()

    def test_register_and_get(self, registry):
        engine = PyMuPDFEngine()
        registry.register("pymupdf", engine)
        assert registry.get("pymupdf") is engine

    def test_list_all(self, registry):
        registry.register("pymupdf", PyMuPDFEngine())
        registry.register("markitdown", MarkItDownEngine())
        assert len(registry.list_all()) == 2

    def test_find_for_file_pdf(self, registry):
        registry.register("pymupdf", PyMuPDFEngine())
        registry.register("markitdown", MarkItDownEngine())
        found = registry.find_for_file(Path("test.pdf"))
        assert len(found) == 1
        assert found[0].name == "PyMuPDF"

    def test_find_for_file_docx(self, registry):
        registry.register("pymupdf", PyMuPDFEngine())
        registry.register("markitdown", MarkItDownEngine())
        found = registry.find_for_file(Path("test.docx"))
        assert len(found) == 1
        assert found[0].name == "MarkItDown"

    def test_list_formats(self, registry):
        registry.register("pymupdf", PyMuPDFEngine())
        registry.register("markitdown", MarkItDownEngine())
        formats = registry.list_formats()
        assert ".pdf" in formats["pymupdf"]
        assert ".docx" in formats["markitdown"]
