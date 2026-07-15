import pytest

from src.quality.quality_evaluator import (
    QualityEvaluator,
    QualityMetrics,
    ConversionMetrics,
    AnonymizationMetrics,
    NERMetrics,
)


class TestConversionMetrics:
    """Testes para ConversionMetrics."""

    def test_create_conversion_metrics(self):
        metrics = ConversionMetrics(
            characters=1000,
            words=200,
            lines=50,
            pages=2,
            processing_time=1.5,
        )
        assert metrics.characters == 1000
        assert metrics.words == 200
        assert metrics.lines == 50
        assert metrics.pages == 2
        assert metrics.processing_time == 1.5

    def test_to_dict(self):
        metrics = ConversionMetrics(characters=1000, words=200, pages=1)
        d = metrics.to_dict()
        assert d["characters"] == 1000
        assert d["words"] == 200
        assert d["lines"] == 0
        assert d["pages"] == 1


class TestAnonymizationMetrics:
    """Testes para AnonymizationMetrics."""

    def test_create_anonymization_metrics(self):
        metrics = AnonymizationMetrics(found=10, anonymized=8)
        assert metrics.found == 10
        assert metrics.anonymized == 8

    def test_coverage(self):
        metrics = AnonymizationMetrics(found=10, anonymized=8)
        assert metrics.coverage == 80.0

    def test_coverage_zero_found(self):
        metrics = AnonymizationMetrics(found=0, anonymized=0)
        assert metrics.coverage == 0.0

    def test_to_dict(self):
        metrics = AnonymizationMetrics(found=10, anonymized=8)
        d = metrics.to_dict()
        assert d["found"] == 10
        assert d["anonymized"] == 8
        assert d["coverage"] == 80.0


class TestNERMetrics:
    """Testes para NERMetrics."""

    def test_create_ner_metrics(self):
        metrics = NERMetrics(
            persons_detected=5,
            organizations_detected=3,
            locations_detected=2,
        )
        assert metrics.persons_detected == 5
        assert metrics.organizations_detected == 3
        assert metrics.locations_detected == 2

    def test_total(self):
        metrics = NERMetrics(
            persons_detected=5,
            organizations_detected=3,
            locations_detected=2,
        )
        assert metrics.total == 10

    def test_to_dict(self):
        metrics = NERMetrics(persons_detected=5)
        d = metrics.to_dict()
        assert d["persons_detected"] == 5
        assert d["total"] == 5


class TestQualityMetrics:
    """Testes para QualityMetrics."""

    def test_create_quality_metrics(self):
        metrics = QualityMetrics(document_name="test.pdf")
        assert metrics.document_name == "test.pdf"

    def test_regex_coverage(self):
        metrics = QualityMetrics()
        metrics.anonymization["cpf"] = AnonymizationMetrics(found=10, anonymized=8)
        metrics.anonymization["cnpj"] = AnonymizationMetrics(found=5, anonymized=5)
        assert metrics.regex_coverage == pytest.approx(86.67, rel=1e-2)

    def test_regex_coverage_no_data(self):
        metrics = QualityMetrics()
        assert metrics.regex_coverage == 0.0

    def test_overall_score(self):
        metrics = QualityMetrics()
        metrics.conversion = ConversionMetrics(characters=1000)
        metrics.anonymization["cpf"] = AnonymizationMetrics(found=10, anonymized=10)
        metrics.ner = NERMetrics(persons_detected=5)
        score = metrics.overall_score
        assert score == 100.0

    def test_to_dict(self):
        metrics = QualityMetrics(document_name="test.pdf")
        d = metrics.to_dict()
        assert d["document_name"] == "test.pdf"
        assert "conversion" in d
        assert "anonymization" in d
        assert "ner" in d
        assert "coverage" in d


class TestQualityEvaluator:
    """Testes para QualityEvaluator."""

    @pytest.fixture
    def evaluator(self):
        return QualityEvaluator()

    def test_evaluate_conversion(self, evaluator):
        original = "Hello World This is a test"
        anonymized = "Hello World This is a test"

        metrics = evaluator.evaluate(original, anonymized, document_name="test.txt")

        assert metrics.conversion.characters == len(original)
        assert metrics.conversion.words == 6
        assert metrics.conversion.lines == 1

    def test_evaluate_anonymization(self, evaluator):
        original = "CPF: 123.456.789-00, Email: test@example.com"
        anonymized = "CPF: [CPF_001], Email: [EMAIL_001]"

        metrics = evaluator.evaluate(original, anonymized)

        assert metrics.anonymization["cpf"].found == 1
        assert metrics.anonymization["cpf"].anonymized == 1
        assert metrics.anonymization["email"].found == 1
        assert metrics.anonymization["email"].anonymized == 1

    def test_evaluate_ner(self, evaluator):
        metadata = {
            "anonymization_stats": {
                "categories_found": {"PESSOA": 5, "EMPRESA": 3, "LOCAL": 2}
            }
        }

        metrics = evaluator.evaluate("", "", metadata=metadata)

        assert metrics.ner.persons_detected == 5
        assert metrics.ner.organizations_detected == 3
        assert metrics.ner.locations_detected == 2

    def test_save_and_load_report(self, evaluator, tmp_path):
        metrics = QualityMetrics(document_name="test.pdf")
        metrics.conversion = ConversionMetrics(characters=1000, words=200)
        metrics.anonymization["cpf"] = AnonymizationMetrics(found=5, anonymized=5)

        output_path = tmp_path / "quality.json"
        evaluator.save_report(metrics, output_path)

        assert output_path.exists()

        loaded = evaluator.load_report(output_path)
        assert loaded.document_name == "test.pdf"
        assert loaded.conversion.characters == 1000
        assert loaded.anonymization["cpf"].found == 5

    def test_evaluate_empty_content(self, evaluator):
        metrics = evaluator.evaluate("", "")
        assert metrics.conversion.characters == 0
        assert metrics.conversion.words == 0
