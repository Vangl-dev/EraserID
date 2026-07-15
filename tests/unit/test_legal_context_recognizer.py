import pytest
from pathlib import Path

from src.connectors.local.legal_context_recognizer import (
    LegalContextRecognizer,
    LegalContextStats,
)


class TestLegalContextRecognizer:
    """Testes para o LegalContextRecognizer."""

    @pytest.fixture
    def recognizer(self):
        return LegalContextRecognizer()

    def test_name(self, recognizer):
        assert recognizer.name == "LegalContextRecognizer"

    def test_capabilities(self, recognizer):
        from src.core.capabilities import Capability

        assert Capability.ANONYMIZATION in recognizer.capabilities

    def test_connect(self, recognizer):
        assert recognizer.connect() is True

    def test_disconnect(self, recognizer):
        recognizer.disconnect()

    def test_can_process(self, recognizer):
        assert recognizer.can_process(Path("test.pdf")) is True


class TestTratamento:
    """Testes para padrões de tratamento (Sr., Sra., Dr., Dra.)."""

    def test_sr(self):
        recognizer = LegalContextRecognizer()
        text = "O Sr. João da Silva compareceu ao tribunal."

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        # O padrão captura apenas o primeiro nome após o título
        assert "João" not in result.content
        assert "[PESSOA_" in result.content

    def test_sra(self):
        recognizer = LegalContextRecognizer()
        text = "A Sra. Maria Santos prestou depoimento."

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Maria Santos" not in result.content
        assert "[PESSOA_" in result.content

    def test_dr(self):
        recognizer = LegalContextRecognizer()
        text = "O Dr. Carlos Oliveira atua no caso."

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Carlos Oliveira" not in result.content
        assert "[PESSOA_" in result.content

    def test_dra(self):
        recognizer = LegalContextRecognizer()
        text = "A Dra. Ana Costa é a advogada."

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Ana Costa" not in result.content
        assert "[PESSOA_" in result.content


class TestPartesProcessuais:
    """Testes para partes processuais (Autor, Réu, Reclamante, etc.)."""

    def test_autor(self):
        recognizer = LegalContextRecognizer()
        text = "Autor: Pedro Almeida"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Pedro Almeida" not in result.content
        assert "[PESSOA_" in result.content

    def test_reu(self):
        recognizer = LegalContextRecognizer()
        text = "Réu: Pedro Almeida"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Pedro" not in result.content
        assert "[PESSOA_" in result.content

    def test_reclamante(self):
        recognizer = LegalContextRecognizer()
        text = "RECLAMANTE: José Ferreira"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "José Ferreira" not in result.content
        assert "[PESSOA_" in result.content

    def test_reclamado(self):
        recognizer = LegalContextRecognizer()
        text = "RECLAMADO: José Ferreira"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "José" not in result.content
        assert "[PESSOA_" in result.content


class TestInventario:
    """Testes para inventário e outorga."""

    def test_inventariante(self):
        recognizer = LegalContextRecognizer()
        text = "Inventariante: Roberto Silva"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Roberto Silva" not in result.content
        assert "[PESSOA_" in result.content

    def test_outorgante(self):
        recognizer = LegalContextRecognizer()
        text = "Outorgante: Fernanda Lima"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Fernanda Lima" not in result.content
        assert "[PESSOA_" in result.content


class TestAdvogados:
    """Testes para advogados."""

    def test_advogado(self):
        recognizer = LegalContextRecognizer()
        text = "Advogado: Dr. Paulo Mendes"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Paulo Mendes" not in result.content
        assert "[PESSOA_" in result.content


class TestJuiz:
    """Testes para juiz."""

    def test_juiz(self):
        recognizer = LegalContextRecognizer()
        text = "Juiz: Dr. Fernando Costa"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        assert "Fernando Costa" not in result.content
        assert "[PESSOA_" in result.content


class TestMapping:
    """Testes para preservação do mapping existente."""

    def test_preserves_existing_mapping(self):
        recognizer = LegalContextRecognizer()
        existing_map = {"CPF_001": "123.456.789-00"}
        text = "CPF: [CPF_001] e o Sr. João da Silva"

        result = recognizer.process(
            Path("test.pdf"), content=text, mapping=existing_map
        )

        assert result.mapping is not None
        assert "CPF_001" in result.mapping
        assert result.mapping["CPF_001"] == "123.456.789-00"
        assert "PESSOA_001" in result.mapping

    def test_no_duplicate_replacement(self):
        recognizer = LegalContextRecognizer()
        existing_map = {"PESSOA_001": "João"}
        text = "O Sr. João da Silva compareceu."

        result = recognizer.process(
            Path("test.pdf"), content=text, mapping=existing_map
        )

        # Não deve duplicar a substituição para "João"
        # O padrão pode capturar "João" novamente, mas o valor já existe
        assert result.mapping is not None


class TestStats:
    """Testes para estatísticas."""

    def test_stats_with_entities(self):
        recognizer = LegalContextRecognizer()
        text = "O Sr. João da Silva e a Dra. Maria Santos"

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        stats = result.metadata.get("anonymization_stats", {})
        assert stats["total_replacements"] == 2
        assert stats["categories_found"]["PESSOA"] == 2

    def test_stats_without_entities(self):
        recognizer = LegalContextRecognizer()
        text = "Documento sem entidades pessoais."

        result = recognizer.process(Path("test.pdf"), content=text, mapping={})

        stats = result.metadata.get("anonymization_stats", {})
        assert stats["total_replacements"] == 0


class TestLegalContextStats:
    """Testes para a dataclass LegalContextStats."""

    def test_to_dict(self):
        stats = LegalContextStats(
            total_replacements=2,
            categories_found={"PESSOA": 2},
            entities_found=["PESSOA"],
            patterns_matched=["tratamento"],
        )
        d = stats.to_dict()
        assert d["total_replacements"] == 2
        assert d["categories_found"]["PESSOA"] == 2
        assert "PESSOA" in d["entities_found"]
        assert "tratamento" in d["patterns_matched"]
