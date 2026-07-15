import pytest
from pathlib import Path

from tests.laboratory import load_catalog


class TestLaboratoryCatalog:
    """Testes para o catálogo do laboratório."""

    @pytest.fixture
    def catalog_path(self):
        return Path(__file__).parent / "catalog.yaml"

    def test_catalog_exists(self, catalog_path):
        assert catalog_path.exists()

    def test_load_catalog(self, catalog_path):
        documents = load_catalog(catalog_path)
        assert len(documents) > 0

    def test_document_has_required_fields(self, catalog_path):
        documents = load_catalog(catalog_path)
        for doc in documents:
            assert doc.id is not None
            assert doc.filename is not None
            assert doc.category is not None
            assert doc.source is not None
            assert doc.type is not None
            assert doc.pages > 0

    def test_document_categories(self, catalog_path):
        documents = load_catalog(catalog_path)
        valid_categories = {
            "jucesp",
            "tribunais",
            "contratos",
            "peticoes",
            "inventarios",
            "matriculas",
            "digitalizados",
        }
        for doc in documents:
            assert doc.category in valid_categories, f"Invalid category: {doc.category}"

    def test_document_ids_unique(self, catalog_path):
        documents = load_catalog(catalog_path)
        ids = [doc.id for doc in documents]
        assert len(ids) == len(set(ids)), "Document IDs must be unique"


class TestLaboratoryStructure:
    """Testes para a estrutura de diretórios do laboratório."""

    def test_laboratory_directory_exists(self):
        lab_dir = Path(__file__).parent
        assert lab_dir.exists()

    def test_subdirectories_exist(self):
        lab_dir = Path(__file__).parent
        expected_dirs = [
            "jucesp",
            "tribunais",
            "contratos",
            "inventarios",
            "matriculas",
            "digitalizados",
        ]
        for dirname in expected_dirs:
            subdir = lab_dir / dirname
            assert subdir.exists(), f"Missing subdirectory: {dirname}"

    def test_catalog_file_exists(self):
        catalog = Path(__file__).parent / "catalog.yaml"
        assert catalog.exists()

    def test_benchmark_runner_exists(self):
        runner = Path(__file__).parent / "run_benchmark.py"
        assert runner.exists()

    def test_problem_classification_exists(self):
        classification = Path(__file__).parent / "PROBLEM_CLASSIFICATION.md"
        assert classification.exists()

    def test_document_report_template_exists(self):
        template = Path(__file__).parent / "DOCUMENT_REPORT_TEMPLATE.md"
        assert template.exists()
