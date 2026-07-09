import pytest
from src.connectors.local.regex_connector import SpacyConnector


class TestSpacyConnector:
    @pytest.fixture
    def connector(self):
        return SpacyConnector()

    def test_name(self, connector):
        assert connector.name == "SpacyAnonymizer"

    def test_capabilities(self, connector):
        from src.core.capabilities import Capability
        assert Capability.ANONYMIZATION in connector.capabilities

    def test_connect(self, connector):
        result = connector.connect()
        assert result is True

    def test_process_detects_person(self, connector):
        connector.connect()
        from pathlib import Path

        content = "Maria Silva é a advogada do caso."
        result = connector.process(Path("test.txt"), content=content, mapping={})

        assert result.anonymized is True
        assert "Maria Silva" not in result.content
        assert "PESSOA" in str(result.mapping)

    def test_process_detects_organization(self, connector):
        connector.connect()
        from pathlib import Path

        content = "A Empresa ABC Ltda foi contratada."
        result = connector.process(Path("test.txt"), content=content, mapping={})

        assert result.anonymized is True
        assert "Empresa ABC Ltda" not in result.content
        assert "EMPRESA" in str(result.mapping)

    def test_process_detects_location(self, connector):
        connector.connect()
        from pathlib import Path

        content = "O escritório fica em São Paulo."
        result = connector.process(Path("test.txt"), content=content, mapping={})

        assert result.anonymized is True
        assert "São Paulo" not in result.content
        assert "LOCAL" in str(result.mapping)

    def test_process_with_existing_mapping(self, connector):
        connector.connect()
        from pathlib import Path

        existing_mapa = {"CPF_001": "123.456.789-00"}
        content = "Maria Silva tem CPF 123.456.789-00."
        result = connector.process(
            Path("test.txt"),
            content=content,
            mapping=existing_mapa
        )

        assert "CPF_001" in result.mapping
        assert "PESSOA" in str(result.mapping)

    def test_process_without_spacy(self):
        connector = SpacyConnector()
        connector._available = False

        from pathlib import Path

        content = "Maria Silva é a advogada."
        result = connector.process(Path("test.txt"), content=content, mapping={})

        assert result.anonymized is False
        assert "Maria Silva" in result.content
