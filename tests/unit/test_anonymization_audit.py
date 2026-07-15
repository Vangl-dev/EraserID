import os
from pathlib import Path
from unittest.mock import patch


class TestDebugInstrumentation:
    """Testes para a instrumentação DEBUG da anonimização."""

    def test_debug_flag_defaults_to_false(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("ERASERID_DEBUG_ANONYMIZATION", None)
            import importlib
            import src.connectors.local.regex_connector as mod

            importlib.reload(mod)
            assert mod.DEBUG_ENABLED is False

    def test_debug_flag_enabled_with_1(self):
        with patch.dict(os.environ, {"ERASERID_DEBUG_ANONYMIZATION": "1"}):
            import importlib
            import src.connectors.local.regex_connector as mod

            importlib.reload(mod)
            assert mod.DEBUG_ENABLED is True

    def test_debug_flag_enabled_with_true(self):
        with patch.dict(os.environ, {"ERASERID_DEBUG_ANONYMIZATION": "true"}):
            import importlib
            import src.connectors.local.regex_connector as mod

            importlib.reload(mod)
            assert mod.DEBUG_ENABLED is True

    def test_debug_flag_enabled_with_yes(self):
        with patch.dict(os.environ, {"ERASERID_DEBUG_ANONYMIZATION": "yes"}):
            import importlib
            import src.connectors.local.regex_connector as mod

            importlib.reload(mod)
            assert mod.DEBUG_ENABLED is True

    def test_debug_flag_disabled_with_other(self):
        with patch.dict(os.environ, {"ERASERID_DEBUG_ANONYMIZATION": "0"}):
            import importlib
            import src.connectors.local.regex_connector as mod

            importlib.reload(mod)
            assert mod.DEBUG_ENABLED is False


class TestRegexConnectorBehavior:
    """Testes para garantir que a instrumentação não altera comportamento."""

    def test_regex_connector_produces_same_result(self):
        from src.connectors.local.regex_connector import RegexConnector

        connector = RegexConnector()
        text = "CPF: 123.456.789-00, Email: test@example.com"

        result1 = connector.process(Path("test.pdf"), content=text)

        result2 = connector.process(Path("test.pdf"), content=text)

        assert result1.content == result2.content
        assert result1.mapping == result2.mapping

    def test_regex_connector_anonymizes_correctly(self):
        from src.connectors.local.regex_connector import RegexConnector

        connector = RegexConnector()
        text = "CPF: 123.456.789-00"

        result = connector.process(Path("test.pdf"), content=text)

        assert "123.456.789-00" not in result.content
        assert "[CPF_001]" in result.content
        assert result.mapping is not None
        assert result.mapping["CPF_001"] == "123.456.789-00"

    def test_regex_connector_returns_stats(self):
        from src.connectors.local.regex_connector import RegexConnector

        connector = RegexConnector()
        text = "CPF: 123.456.789-00, CNPJ: 12.345.678/0001-90"

        result = connector.process(Path("test.pdf"), content=text)

        stats = result.metadata.get("anonymization_stats", {})
        assert stats["total_replacements"] == 2
        assert stats["categories_found"]["CPF"] == 1
        assert stats["categories_found"]["CNPJ"] == 1


class TestSpacyConnectorBehavior:
    """Testes para garantir que a instrumentação não altera comportamento."""

    def test_spacy_connector_handles_unavailable(self):
        from src.connectors.local.regex_connector import SpacyConnector
        from src.core.models.document import AnonymizationState

        connector = SpacyConnector()
        connector._available = False

        result = connector.process(
            Path("test.pdf"),
            content="João da Silva é advogado",
            mapping={},
        )

        assert "João da Silva" in result.content
        assert result.anonymization_state == AnonymizationState.NOT_REQUESTED

    def test_spacy_connector_preserves_mapping(self):
        from src.connectors.local.regex_connector import SpacyConnector

        connector = SpacyConnector()
        existing_map = {"CPF_001": "123.456.789-00"}

        result = connector.process(
            Path("test.pdf"),
            content="CPF: [CPF_001]",
            mapping=existing_map,
        )

        assert result.mapping is not None
        assert "CPF_001" in result.mapping
        assert result.mapping["CPF_001"] == "123.456.789-00"


class TestPipelineDebug:
    """Testes para a instrumentação do pipeline."""

    def test_pipeline_debug_flag(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("ERASERID_DEBUG_ANONYMIZATION", None)
            import importlib
            import src.services.pipeline_engine as mod

            importlib.reload(mod)
            assert mod.DEBUG_ENABLED is False

    def test_pipeline_debug_enabled(self):
        with patch.dict(os.environ, {"ERASERID_DEBUG_ANONYMIZATION": "1"}):
            import importlib
            import src.services.pipeline_engine as mod

            importlib.reload(mod)
            assert mod.DEBUG_ENABLED is True
