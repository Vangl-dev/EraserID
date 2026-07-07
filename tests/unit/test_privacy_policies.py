import pytest

from src.policies.privacy_analysis import PrivacyAnalysisPolicy
from src.policies.privacy_confirmation import PrivacyConfirmationPolicy


class MockConnector:
    def __init__(self, capabilities=None):
        self._caps = capabilities or set()

    @property
    def name(self):
        return "mock"

    @property
    def capabilities(self):
        return self._caps


class TestPrivacyAnalysisPolicy:
    @pytest.fixture
    def policy(self):
        return PrivacyAnalysisPolicy()

    def test_name(self, policy):
        assert policy.name == "Análise de Privacidade"

    def test_analyze_clean_content(self, policy):
        analysis = policy.analyze_content("Documento limpo")
        assert len(analysis.findings) == 0

    def test_analyze_content_with_cpf(self, policy):
        analysis = policy.analyze_content("CPF: 123.456.789-00")
        assert len(analysis.findings) > 0


class TestPrivacyConfirmationPolicy:
    @pytest.fixture
    def policy(self):
        def callback(data):
            return True
        return PrivacyConfirmationPolicy(callback)

    def test_name(self, policy):
        assert policy.name == "Confirmação de Privacidade"

    def test_requires_confirmation_always(self, policy):
        assert policy.requires_confirmation() is True

    def test_build_confirmation_data(self, policy):
        data = policy.build_confirmation_data("test.pdf")
        assert data["file_name"] == "test.pdf"
        assert "summary" in data
        assert "external_service_info" in data
        assert "retention_info" in data

    def test_confirm_calls_callback(self):
        called = []

        def callback(data):
            called.append(data)
            return True

        policy = PrivacyConfirmationPolicy(callback)
        result = policy.confirm("test.pdf")
        assert result is True
        assert len(called) == 1
