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

    def test_core_documents_exist(self, catalog_path):
        documents = load_catalog(catalog_path)
        core_docs = [doc for doc in documents if doc.tier == "core"]
        assert len(core_docs) >= 5, "Must have at least 5 CORE documents"

    def test_document_has_tier(self, catalog_path):
        documents = load_catalog(catalog_path)
        valid_tiers = {"core", "extended", "experimental"}
        for doc in documents:
            assert doc.tier in valid_tiers, f"Invalid tier: {doc.tier}"

    def test_document_has_difficulty(self, catalog_path):
        documents = load_catalog(catalog_path)
        valid_difficulties = {"easy", "medium", "hard", "extreme"}
        for doc in documents:
            assert doc.difficulty in valid_difficulties, (
                f"Invalid difficulty: {doc.difficulty}"
            )

    def test_document_has_min_quality(self, catalog_path):
        documents = load_catalog(catalog_path)
        for doc in documents:
            assert doc.min_quality is not None, f"Missing min_quality for {doc.id}"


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

    def test_lab_index_exists(self):
        lab_index = Path(__file__).parent / "LAB_INDEX.md"
        assert lab_index.exists()
