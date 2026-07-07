import pytest
from pathlib import Path

from src.connectors.local.regex_connector import RegexConnector
from src.core.models.document import DocumentResult


class TestRegexConnector:
    @pytest.fixture
    def connector(self):
        return RegexConnector()

    @pytest.fixture
    def sample_document(self):
        return DocumentResult(
            original_path=Path("test.txt"),
            content="CPF 123.456.789-00 e email joao@exemplo.com",
        )

    def test_name(self, connector):
        assert connector.name == "RegexAnonymizer"

    def test_capabilities(self, connector):
        from src.core.capabilities import Capability

        assert Capability.ANONYMIZATION in connector.capabilities

    def test_can_process_any_file(self, connector):
        assert connector.can_process(Path("any.txt"))
        assert connector.can_process(Path("any.pdf"))

    def test_process_anonymizes_cpf(self, connector, sample_document):
        result = connector.process(
            sample_document.original_path,
            content=sample_document.content,
        )
        assert result.anonymized is True
        assert "123.456.789-00" not in result.content
        assert "joao@exemplo.com" not in result.content
        assert "[CPF_001]" in result.content
        assert "[EMAIL_001]" in result.content

    def test_process_generates_mapping(self, connector, sample_document):
        result = connector.process(
            sample_document.original_path,
            content=sample_document.content,
        )
        assert result.mapping is not None
        assert "CPF_001" in result.mapping
        assert result.mapping["CPF_001"] == "123.456.789-00"

    def test_connect_disconnect(self, connector):
        assert connector.connect() is True
        connector.disconnect()
