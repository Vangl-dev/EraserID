import pytest

from src.validation.validation_engine import (
    ValidationEngine,
    ValidationResult,
    ValidationLevel,
    ResidualEntity,
    ValidationCheck,
)


class TestValidationLevel:
    """Testes para ValidationLevel."""

    def test_levels_exist(self):
        assert ValidationLevel.VERDE.value == "verde"
        assert ValidationLevel.AMARELO.value == "amarelo"
        assert ValidationLevel.LARANJA.value == "laranja"
        assert ValidationLevel.VERMELHO.value == "vermelho"


class TestResidualEntity:
    """Testes para ResidualEntity."""

    def test_create_entity(self):
        entity = ResidualEntity(type="cpf", value="123.456.789-00")
        assert entity.type == "cpf"
        assert entity.value == "123.456.789-00"

    def test_to_dict(self):
        entity = ResidualEntity(type="cpf", value="123.456.789-00", severity="high")
        d = entity.to_dict()
        assert d["type"] == "cpf"
        assert d["value"] == "123.456.789-00"
        assert d["severity"] == "high"


class TestValidationResult:
    """Testes para ValidationResult."""

    def test_create_result(self):
        result = ValidationResult(document_name="test.pdf")
        assert result.document_name == "test.pdf"
        assert result.level == ValidationLevel.VERDE
        assert result.score == 100

    def test_total_residual(self):
        result = ValidationResult()
        result.residual_entities.append(ResidualEntity(type="cpf", value="123"))
        result.residual_entities.append(ResidualEntity(type="email", value="a@b.com"))
        assert result.total_residual == 2

    def test_is_safe(self):
        result = ValidationResult(level=ValidationLevel.VERDE)
        assert result.is_safe is True

        result.level = ValidationLevel.AMARELO
        assert result.is_safe is False

    def test_to_dict(self):
        result = ValidationResult(document_name="test.pdf")
        d = result.to_dict()
        assert d["document_name"] == "test.pdf"
        assert d["level"] == "verde"
        assert d["score"] == 100


class TestValidationCheck:
    """Testes para ValidationCheck."""

    def test_create_check(self):
        check = ValidationCheck(name="residual_cpf", passed=True)
        assert check.name == "residual_cpf"
        assert check.passed is True

    def test_to_dict(self):
        check = ValidationCheck(name="residual_cpf", passed=False, found=2)
        d = check.to_dict()
        assert d["name"] == "residual_cpf"
        assert d["passed"] is False
        assert d["found"] == 2


class TestValidationEngine:
    """Testes para ValidationEngine."""

    @pytest.fixture
    def engine(self):
        return ValidationEngine()

    def test_validate_clean_document(self, engine):
        content = "Este é um documento limpo sem dados pessoais."
        result = engine.validate(content, document_name="clean.txt")

        assert result.level == ValidationLevel.VERDE
        assert result.score == 100
        assert result.total_residual == 0
        assert result.is_safe is True

    def test_validate_with_cpf(self, engine):
        content = "CPF: 123.456.789-00"
        result = engine.validate(content, document_name="cpf.txt")

        assert result.level == ValidationLevel.AMARELO
        assert result.score == 80
        assert result.total_residual == 1
        assert result.residual_entities[0].type == "cpf"

    def test_validate_with_cnpj(self, engine):
        content = "CNPJ: 12.345.678/0001-90"
        result = engine.validate(content, document_name="cnpj.txt")

        assert result.total_residual == 1
        assert result.residual_entities[0].type == "cnpj"

    def test_validate_with_processo(self, engine):
        content = "Processo: 1234567-89.2023.8.26.0100"
        result = engine.validate(content, document_name="processo.txt")

        assert result.total_residual == 1
        assert result.residual_entities[0].type == "processo"

    def test_validate_with_rg(self, engine):
        content = "RG: 12.345.678-9"
        result = engine.validate(content, document_name="rg.txt")

        assert result.total_residual == 1
        assert result.residual_entities[0].type == "rg"

    def test_validate_with_telefone(self, engine):
        content = "Telefone: (11) 99999-9999"
        result = engine.validate(content, document_name="tel.txt")

        assert result.total_residual == 1
        assert result.residual_entities[0].type == "telefone"

    def test_validate_with_email(self, engine):
        content = "Email: usuario@exemplo.com"
        result = engine.validate(content, document_name="email.txt")

        assert result.total_residual == 1
        assert result.residual_entities[0].type == "email"

    def test_validate_with_url(self, engine):
        content = "Site: https://www.exemplo.com.br"
        result = engine.validate(content, document_name="url.txt")

        assert result.total_residual == 1
        assert result.residual_entities[0].type == "url"

    def test_validate_with_ip(self, engine):
        content = "IP: 192.168.1.1"
        result = engine.validate(content, document_name="ip.txt")

        assert result.total_residual == 1
        assert result.residual_entities[0].type == "ip"

    def test_validate_with_named_entities(self, engine):
        metadata = {
            "anonymization_stats": {
                "categories_found": {"PESSOA": 3, "EMPRESA": 2, "LOCAL": 1}
            }
        }
        result = engine.validate("", metadata=metadata, document_name="ner.txt")

        assert result.total_residual == 6
        pessoa_entities = [e for e in result.residual_entities if e.type == "pessoa"]
        assert len(pessoa_entities) == 3

    def test_validate_empty_content(self, engine):
        result = engine.validate("", document_name="empty.txt")

        assert result.level == ValidationLevel.VERDE
        assert result.score == 100
        assert result.total_residual == 0

    def test_validate_multiple_entities(self, engine):
        content = "CPF: 123.456.789-00, Email: test@example.com"
        result = engine.validate(content, document_name="multi.txt")

        assert result.total_residual == 2
        types = {e.type for e in result.residual_entities}
        assert "cpf" in types
        assert "email" in types

    def test_recommendations_for_clean(self, engine):
        result = engine.validate("Documento limpo", document_name="clean.txt")

        assert len(result.recommendations) == 1
        assert "removidos" in result.recommendations[0].lower()

    def test_recommendations_for_dirty(self, engine):
        content = "CPF: 123.456.789-00, Email: test@example.com"
        result = engine.validate(content, document_name="dirty.txt")

        assert len(result.recommendations) >= 2

    def test_checks_passed_and_failed(self, engine):
        content = "CPF: 123.456.789-00"
        result = engine.validate(content, document_name="checks.txt")

        assert "residual_cpf" in result.checks_failed
        assert "residual_cnpj" in result.checks_passed

    def test_score_calculation(self, engine):
        content = "CPF: 123.456.789-00"
        result = engine.validate(content, document_name="score.txt")

        assert result.score == 80  # 100 - 20 for CPF

    def test_level_classification(self, engine):
        # VERDE
        result1 = engine.validate("Documento limpo", document_name="v.txt")
        assert result1.level == ValidationLevel.VERDE

        # AMARELO
        content2 = "CPF: 123.456.789-00"
        result2 = engine.validate(content2, document_name="a.txt")
        assert result2.level == ValidationLevel.AMARELO

        # LARANJA
        content3 = "CPF: 123.456.789-00, CNPJ: 12.345.678/0001-90"
        result3 = engine.validate(content3, document_name="l.txt")
        assert result3.level == ValidationLevel.LARANJA

        # VERMELHO
        content4 = "CPF: 123.456.789-00, CNPJ: 12.345.678/0001-90, Processo: 1234567-89.2023.8.26.0100, RG: 12.345.678-9"
        result4 = engine.validate(content4, document_name="vm.txt")
        assert result4.level == ValidationLevel.VERMELHO


class TestValidationSaveLoad:
    """Testes para save/load de relatórios."""

    @pytest.fixture
    def engine(self):
        return ValidationEngine()

    def test_save_and_load_report(self, engine, tmp_path):
        result = ValidationResult(document_name="test.pdf")
        result.residual_entities.append(
            ResidualEntity(type="cpf", value="123.456.789-00")
        )
        result.score = 80
        result.level = ValidationLevel.AMARELO

        output_path = tmp_path / "validation.json"
        engine.save_report(result, output_path)

        assert output_path.exists()

        loaded = engine.load_report(output_path)
        assert loaded.document_name == "test.pdf"
        assert loaded.score == 80
        assert loaded.level == ValidationLevel.AMARELO
        assert len(loaded.residual_entities) == 1
