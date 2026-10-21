import pytest
from pathlib import Path

from src.connectors.local.pymupdf_connector import PyMuPDFConnector
from src.connectors.local.markitdown_connector import MarkItDownConnector
from src.core.capabilities import Capability


class TestPyMuPDFConnector:
    @pytest.fixture
    def connector(self):
        return PyMuPDFConnector()

    def test_name(self, connector):
        assert connector.name == "PyMuPDF"

    def test_capabilities(self, connector):
        assert Capability.PDF in connector.capabilities
        assert Capability.MARKDOWN in connector.capabilities

    def test_can_process_pdf(self, connector):
        assert connector.can_process(Path("test.pdf")) is True

    def test_cannot_process_docx(self, connector):
        assert connector.can_process(Path("test.docx")) is False

    def test_connect(self, connector):
        assert connector.connect() is True

    def test_disconnect(self, connector):
        connector.disconnect()


class TestMarkItDownConnector:
    @pytest.fixture
    def connector(self):
        return MarkItDownConnector()

    def test_name(self, connector):
        assert connector.name == "MarkItDown"

    def test_capabilities(self, connector):
        assert Capability.DOCX in connector.capabilities
        assert Capability.MARKDOWN in connector.capabilities

    def test_can_process_docx(self, connector):
        assert connector.can_process(Path("test.docx")) is True

    def test_does_not_claim_odt(self, connector):
        # O MarkItDown não tem conversor de ODT (BUG-013).
        assert connector.can_process(Path("test.odt")) is False

    def test_can_process_txt(self, connector):
        assert connector.can_process(Path("test.txt")) is True

    def test_can_process_html(self, connector):
        assert connector.can_process(Path("test.html")) is True

    def test_cannot_process_pdf(self, connector):
        assert connector.can_process(Path("test.pdf")) is False

    def test_connect(self, connector):
        assert connector.connect() is True

    def test_disconnect(self, connector):
        connector.disconnect()
