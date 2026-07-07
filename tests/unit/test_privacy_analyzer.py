import pytest

from src.core.privacy_analyzer import PrivacyAnalyzer
from src.core.privacy import DataType


class TestPrivacyAnalyzer:
    @pytest.fixture
    def analyzer(self):
        return PrivacyAnalyzer()

    def test_no_personal_data(self, analyzer):
        content = "Este é um documento sem dados pessoais."
        result = analyzer.analyze(content)
        assert len(result.findings) == 0

    def test_detects_cpf(self, analyzer):
        content = "Meu CPF é 123.456.789-00"
        result = analyzer.analyze(content)
        assert any(f.data_type == DataType.CPF for f in result.findings)
        assert any(f.count == 1 for f in result.findings)

    def test_detects_cnpj(self, analyzer):
        content = "CNPJ: 12.345.678/0001-90"
        result = analyzer.analyze(content)
        assert any(f.data_type == DataType.CNPJ for f in result.findings)

    def test_detects_email(self, analyzer):
        content = "Email: usuario@exemplo.com"
        result = analyzer.analyze(content)
        assert any(f.data_type == DataType.EMAIL for f in result.findings)

    def test_detects_phone(self, analyzer):
        content = "Telefone: (11) 98765-4321"
        result = analyzer.analyze(content)
        assert any(f.data_type == DataType.PHONE for f in result.findings)

    def test_detects_process(self, analyzer):
        content = "Processo: 1234567-89.2024.8.26.0100"
        result = analyzer.analyze(content)
        assert any(f.data_type == DataType.PROCESS for f in result.findings)

    def test_detects_rg(self, analyzer):
        content = "RG: 12.345.678-9"
        result = analyzer.analyze(content)
        assert any(f.data_type == DataType.RG for f in result.findings)

    def test_detects_oab(self, analyzer):
        content = "OAB: 123456/SP"
        result = analyzer.analyze(content)
        assert any(f.data_type == DataType.OAB for f in result.findings)

    def test_summary_format(self, analyzer):
        content = "CPF: 123.456.789-00"
        result = analyzer.analyze(content)
        assert "Dados identificados" in result.summary
        assert "CPF" in result.summary

    def test_summary_no_raw_data(self, analyzer):
        content = "CPF: 123.456.789-00"
        result = analyzer.analyze(content)
        assert "123.456.789-00" not in result.summary

    def test_summary_no_judgment(self, analyzer):
        content = "CPF: 123.456.789-00"
        result = analyzer.analyze(content)
        assert "recomenda" not in result.summary.lower()
        assert "deve" not in result.summary.lower()
        assert "pode" not in result.summary.lower()
        assert "não pode" not in result.summary.lower()

    def test_external_info(self, analyzer):
        content = "CPF: 123.456.789-00"
        result = analyzer.analyze(content)
        assert "serviço externo" in result.external_service_info.lower()

    def test_retention_info(self, analyzer):
        content = "CPF: 123.456.789-00"
        result = analyzer.analyze(content)
        assert "inalterado" in result.retention_info.lower()
        assert "não controla" in result.retention_info.lower()
