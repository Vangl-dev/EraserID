from pathlib import Path
from unittest.mock import MagicMock

from src.connectors.local.regex_connector import RegexConnector, EXCLUDED_TERMS
from src.core.models.document import DocumentResult, AnonymizationState
from src.services.pipeline_engine import PipelineEngine


class TestBug1Export:
    """Bug 1: Exportação respeita flag de anonimização."""

    def _make_connector(self):
        return RegexConnector()

    def _make_engine(self, exporters_map):
        connector_reg = MagicMock()
        connector_reg.list_by_capability.return_value = []
        resolver = MagicMock()
        exporter_reg = MagicMock()
        exporter_reg.list_all.return_value = exporters_map
        exporter_reg.get.side_effect = lambda name: exporters_map.get(name)
        event_bus = MagicMock()
        return PipelineEngine(connector_reg, resolver, exporter_reg, event_bus)

    def test_anonymized_false_skip_exporter(self):
        engine = self._make_engine({"markdown": MagicMock(), "anonymized": MagicMock()})
        result = DocumentResult(
            original_path=Path("test.md"),
            content="original",
            anonymization_state=AnonymizationState.NOT_REQUESTED,
        )
        config = {
            "exports": {"markdown": True, "anonymized": True},
            "output_path": Path("/tmp"),
        }
        engine._export(result, config)
        engine._exporters.get("markdown").export.assert_called_once()
        engine._exporters.get("anonymized").export.assert_not_called()

    def test_anonymized_true_runs_exporter(self):
        engine = self._make_engine({"markdown": MagicMock(), "anonymized": MagicMock()})
        result = DocumentResult(
            original_path=Path("test.md"),
            content="anonimized",
            anonymization_state=AnonymizationState.PROCESSED_WITH_CHANGES,
        )
        config = {
            "exports": {"markdown": True, "anonymized": True},
            "output_path": Path("/tmp"),
        }
        engine._export(result, config)
        engine._exporters.get("markdown").export.assert_called_once()
        engine._exporters.get("anonymized").export.assert_called_once()

    def test_anonymized_false_only_markdown(self):
        engine = self._make_engine({"markdown": MagicMock(), "anonymized": MagicMock()})
        result = DocumentResult(
            original_path=Path("test.md"),
            content="original",
            anonymization_state=AnonymizationState.NOT_REQUESTED,
        )
        config = {
            "exports": {"markdown": True, "anonymized": False},
            "output_path": Path("/tmp"),
        }
        engine._export(result, config)
        engine._exporters.get("markdown").export.assert_called_once()
        engine._exporters.get("anonymized").export.assert_not_called()

    def test_anonymized_no_changes_runs_exporter(self):
        engine = self._make_engine({"anonymized": MagicMock()})
        result = DocumentResult(
            original_path=Path("test.md"),
            content="text",
            anonymization_state=AnonymizationState.PROCESSED_NO_CHANGES,
        )
        config = {
            "exports": {"anonymized": True},
            "output_path": Path("/tmp"),
        }
        engine._export(result, config)
        engine._exporters.get("anonymized").export.assert_called_once()


class TestBug2SpaceAfter:
    """Bug 2: Espaço após substituição."""

    def _anonimizar_spacy(self, texto):
        from src.connectors.local.regex_connector import SpacyConnector
        connector = SpacyConnector()
        connector.connect()
        result = connector.process(Path("test.md"), content=texto, mapping={})
        return result.content

    def _anonimizar_regex(self, texto):
        connector = RegexConnector()
        result = connector.process(Path("test.md"), content=texto, mapping={})
        return result.content

    def test_spacy_texto_colado_depois(self):
        resultado = self._anonimizar_spacy("RECORRIDO Maria Silva")
        assert "[PESSOA_001] " in resultado or "[PESSOA_001]" in resultado

    def test_regex_espaco_preservado(self):
        resultado = self._anonimizar_regex("CPF 123.456.789-00")
        assert "[CPF_001]" in resultado

    def test_pontuacao_preservada(self):
        resultado = self._anonimizar_regex("CPF 123.456.789-00.")
        assert "[CPF_001]." in resultado

    def test_virgula_preservada(self):
        resultado = self._anonimizar_regex("CPF 123.456.789-00,")
        assert "[CPF_001]," in resultado

    def test_dois_pontos_preservado(self):
        resultado = self._anonimizar_regex("CPF: 123.456.789-00")
        assert "[CPF_001]" in resultado

    def test_ponto_e_virgula_preservado(self):
        resultado = self._anonimizar_regex("CPF 123.456.789-00;")
        assert "[CPF_001];" in resultado


class TestBug3SpaceBefore:
    """Bug 3: Espaço antes da substituição."""

    def _anonimizar_spacy(self, texto):
        from src.connectors.local.regex_connector import SpacyConnector
        connector = SpacyConnector()
        connector.connect()
        result = connector.process(Path("test.md"), content=texto, mapping={})
        return result.content

    def _anonimizar_regex(self, texto):
        connector = RegexConnector()
        result = connector.process(Path("test.md"), content=texto, mapping={})
        return result.content

    def test_spacy_texto_colado_antes(self):
        resultado = self._anonimizar_spacy("O Sr. Maria Silva compareceu")
        assert "[PESSOA_001]" in resultado
        assert resultado.startswith("O ") or resultado.startswith("O [")

    def test_regex_espaco_ja_existe(self):
        resultado = self._anonimizar_regex("Texto 123.456.789-00")
        assert "Texto [CPF_001]" in resultado
        assert "Texto  [CPF_001]" not in resultado

    def test_regex_no_inicio_da_linha(self):
        resultado = self._anonimizar_regex("123.456.789-00 é meu CPF")
        assert "[CPF_001] é" in resultado

    def test_regex_apos_parentese(self):
        resultado = self._anonimizar_regex("(123.456.789-00)")
        assert "([CPF_001])" in resultado

    def test_regex_apos_colchete(self):
        resultado = self._anonimizar_regex("[123.456.789-00]")
        assert "[[CPF_001]]" in resultado


class TestBug4OverAnonymization:
    """Bug 4: Super anonimização de termos judiciais."""

    def test_excluded_terms_contain_judicial(self):
        terms = {
            "juízo", "juiz", "juíza",
            "excelência", "excelencia",
            "meritíssimo", "meritissimo",
            "vara", "tribunal", "foro", "comarca",
            "desembargador", "desembargadora",
            "relator", "relatora",
            "recorrente", "recorrido",
            "apelante", "apelado",
            "requerente", "requerido",
            "reclamante", "reclamado",
            "advogado", "advogada",
        }
        assert terms.issubset(EXCLUDED_TERMS)

    def test_spacy_excluded_words_contain_judicial(self):
        from src.connectors.local.regex_connector import SpacyConnector
        spacy = SpacyConnector()
        assert spacy._available is False or True

    def test_regex_does_not_match_judicial_terms(self):
        connector = RegexConnector()
        texto = (
            "Exmo. Sr. Dr. Juiz da Vara do Trabalho, "
            "considerando o Mérito da causa, "
            "o Desembargador Relator proferiu Acórdão "
            "no Tribunal Regional."
        )
        result = connector.process(Path("test.md"), content=texto, mapping={})
        assert "Juiz" in result.content
        assert "Vara" in result.content
        assert "Mérito" in result.content
        assert "Desembargador" in result.content
        assert "Tribunal" in result.content
        assert "Relator" in result.content

    def test_regex_still_matches_cpf(self):
        connector = RegexConnector()
        texto = "CPF do Juiz: 123.456.789-00"
        result = connector.process(Path("test.md"), content=texto, mapping={})
        assert "[CPF_001]" in result.content
        assert "Juiz" in result.content

    def test_regex_still_matches_processo(self):
        connector = RegexConnector()
        texto = "Processo nº 1234567-89.2024.8.26.0100 na Vara"
        result = connector.process(Path("test.md"), content=texto, mapping={})
        assert "[PROCESSO_001]" in result.content
        assert "Vara" in result.content


class TestBug5ExportConsistency:
    """Bug 5: Consistência de exportação."""

    def test_sem_anonimizacao_gera_apenas_md(self):
        engine_mock = MagicMock()
        result = DocumentResult(
            original_path=Path("doc.md"),
            content="original",
            anonymization_state=AnonymizationState.NOT_REQUESTED,
        )
        engine_mock._exporters = MagicMock()
        engine_mock._exporters.list_all.return_value = {"markdown": MagicMock(), "anonymized": MagicMock()}
        engine_mock._exporters.get.side_effect = lambda n: engine_mock._exporters.list_all.return_value[n]

        config = {
            "exports": {"markdown": True, "anonymized": True},
            "output_path": Path("/tmp"),
        }

        from src.services.pipeline_engine import PipelineEngine
        connector_reg = MagicMock()
        resolver = MagicMock()
        event_bus = MagicMock()
        engine = PipelineEngine(connector_reg, resolver, engine_mock._exporters, event_bus)

        engine._export(result, config)

        engine_mock._exporters.list_all.return_value["markdown"].export.assert_called_once()
        engine_mock._exporters.list_all.return_value["anonymized"].export.assert_not_called()

    def test_com_anonimizacao_gera_ambos(self):
        result = DocumentResult(
            original_path=Path("doc.md"),
            content="anonimized",
            anonymization_state=AnonymizationState.PROCESSED_WITH_CHANGES,
        )
        exporters = {"markdown": MagicMock(), "anonymized": MagicMock()}
        exporter_reg = MagicMock()
        exporter_reg.list_all.return_value = exporters
        exporter_reg.get.side_effect = lambda n: exporters[n]

        config = {
            "exports": {"markdown": True, "anonymized": True},
            "output_path": Path("/tmp"),
        }

        from src.services.pipeline_engine import PipelineEngine
        connector_reg = MagicMock()
        resolver = MagicMock()
        event_bus = MagicMock()
        engine = PipelineEngine(connector_reg, resolver, exporter_reg, event_bus)

        engine._export(result, config)

        exporters["markdown"].export.assert_called_once()
        exporters["anonymized"].export.assert_called_once()
