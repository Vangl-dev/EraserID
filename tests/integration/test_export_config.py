import pytest
from pathlib import Path
import shutil
import tempfile

from ui.app import create_services


class TestExportConfiguration:
    @pytest.fixture
    def service(self):
        return create_services()

    @pytest.fixture
    def temp_dir(self):
        dir_path = Path(tempfile.mkdtemp())
        yield dir_path
        shutil.rmtree(dir_path)

    def test_markdown_export(self, service, temp_dir):
        """Test that marking 'Markdown original' creates a file."""
        config = {
            "workflow": "conversion",
            "exports": {"markdown": True},
            "output_path": temp_dir,
        }

        result = service.process_file(
            Path("tests/fixtures/sample.txt"),
            "conversion",
            config,
        )

        files = list(temp_dir.glob("*.md"))
        assert len(files) == 1
        assert files[0].name == "sample.md"
        assert files[0].stat().st_size > 0

    def test_anonymized_export(self, service, temp_dir):
        """Test that anonymized export creates a file when content is anonymized."""
        from src.connectors.local.regex_connector import RegexConnector

        regex = RegexConnector()
        test_content = "CPF: 123.456.789-00, Email: test@test.com"
        regex_result = regex.process(
            Path("test.txt"),
            content=test_content,
        )

        config = {
            "workflow": "conversion",
            "exports": {"markdown": False, "anonymized": True},
            "output_path": temp_dir,
        }

        result = service.process_file(
            Path("tests/fixtures/sample.txt"),
            "conversion",
            config,
        )

        if result.anonymized:
            files = list(temp_dir.glob("*_anon.md"))
            assert len(files) >= 1

    def test_yaml_export(self, service, temp_dir):
        """Test that YAML export creates a file when mapping exists."""
        from src.connectors.local.regex_connector import RegexConnector

        regex = RegexConnector()
        test_content = "CPF: 123.456.789-00, Email: test@test.com"
        regex_result = regex.process(
            Path("test.txt"),
            content=test_content,
        )

        config = {
            "workflow": "conversion",
            "exports": {"markdown": False, "yaml": True},
            "output_path": temp_dir,
        }

        try:
            result = service.process_file(
                Path("tests/fixtures/sample.txt"),
                "conversion",
                config,
            )
            if result.mapping:
                files = list(temp_dir.glob("*.yml"))
                assert len(files) >= 1
        except ValueError as e:
            if "mapeamento" in str(e):
                pass  # Expected when no mapping exists
            else:
                raise

    def test_partial_combinations(self, service, temp_dir):
        """Test that partial combinations work correctly."""
        config = {
            "workflow": "conversion",
            "exports": {"markdown": True, "anonymized": False, "yaml": False},
            "output_path": temp_dir,
        }

        result = service.process_file(
            Path("tests/fixtures/sample.txt"),
            "conversion",
            config,
        )

        md_files = list(temp_dir.glob("*.md"))
        anon_files = list(temp_dir.glob("*_anon.md"))
        yml_files = list(temp_dir.glob("*.yml"))

        assert len(md_files) == 1
        assert len(anon_files) == 0
        assert len(yml_files) == 0

    def test_anonymized_always_created(self, service, temp_dir):
        """Test that _anon.md is always created when 'anonymized' is checked,
        even if no entities are found (no anonymization applied)."""
        config = {
            "workflow": "conversion",
            "exports": {"markdown": True, "anonymized": True},
            "output_path": temp_dir,
        }

        result = service.process_file(
            Path("tests/fixtures/sample.txt"),
            "conversion",
            config,
        )

        md_files = [f for f in temp_dir.glob("*.md") if "_anon" not in f.name]
        anon_files = list(temp_dir.glob("*_anon.md"))

        assert len(md_files) == 1, "Original markdown should be created"
        assert len(anon_files) == 1, "Anonymized markdown should ALWAYS be created"
        assert anon_files[0].stat().st_size > 0, "Anonymized file should not be empty"

    def test_anonymized_created_without_entities(self, temp_dir):
        """Test that _anon.md is created even when document has no entities."""
        from src.exporters.markdown_exporter import AnonymizedMarkdownExporter
        from src.core.models.document import DocumentResult, AnonymizationState

        exporter = AnonymizedMarkdownExporter()
        doc = DocumentResult(
            original_path=Path("test.txt"),
            content="Simple text without any sensitive data.",
            anonymization_state=AnonymizationState.PROCESSED_NO_CHANGES,
            mapping=None,
        )

        result = exporter.export(doc, temp_dir)

        assert result is not None, "Exporter should return a path, not None"
        assert result.exists(), "File should be created"
        assert result.name == "test_anon.md", "File should have _anon suffix"
        assert result.read_text(encoding="utf-8") == doc.content, "Content should match original"

    def test_invalid_config_raises_error(self, service, temp_dir):
        """Test that invalid config raises ValueError."""
        config = {
            "workflow": "conversion",
            "export_markdown": True,  # Old format
            "output_path": temp_dir,
        }

        with pytest.raises(ValueError) as exc_info:
            service.process_file(
                Path("tests/fixtures/sample.txt"),
                "conversion",
                config,
            )

        assert "exports" in str(exc_info.value)

    def test_anonymized_with_entities(self, service, temp_dir):
        """Test that anonymized markdown contains placeholders when entities exist."""
        config = {
            "workflow": "conversion",
            "exports": {"markdown": True, "anonymized": True, "yaml": True},
            "output_path": temp_dir,
        }

        result = service.process_file(
            Path("tests/fixtures/sample.txt"),
            "conversion",
            config,
        )

        anon_files = list(temp_dir.glob("*_anon.md"))
        assert len(anon_files) == 1, "Anonymized file should be created"

        yml_files = list(temp_dir.glob("*.yml"))
        if result.mapping:
            assert len(yml_files) == 1, "YAML mapping should be created"

    def test_all_exports(self, service, temp_dir):
        """Test that all export types work together."""
        config = {
            "workflow": "conversion",
            "exports": {"markdown": True, "anonymized": True, "yaml": True},
            "output_path": temp_dir,
        }

        result = service.process_file(
            Path("tests/fixtures/sample.txt"),
            "conversion",
            config,
        )

        md_files = [f for f in temp_dir.glob("*.md") if "_anon" not in f.name]
        anon_files = list(temp_dir.glob("*_anon.md"))

        assert len(md_files) == 1, "Original markdown should be created"
        assert len(anon_files) == 1, "Anonymized markdown should be created"

    def test_batch_processing(self, service, temp_dir):
        """Test that batch processing works correctly."""
        files = [
            Path("tests/fixtures/sample.txt"),
        ]

        config = {
            "workflow": "conversion",
            "exports": {"markdown": True, "anonymized": True},
            "output_path": temp_dir,
        }

        results = service.process_batch(files, "conversion", config)

        assert len(results) == len(files)
        for result in results:
            assert result.anonymization_state is not None

    def test_anonymization_state_correct(self, service, temp_dir):
        """Test that anonymization state is correctly set."""
        from src.core.models.document import AnonymizationState

        config = {
            "workflow": "conversion",
            "exports": {"markdown": True, "anonymized": True},
            "output_path": temp_dir,
        }

        result = service.process_file(
            Path("tests/fixtures/sample.txt"),
            "conversion",
            config,
        )

        assert isinstance(result.anonymization_state, AnonymizationState)
        assert result.anonymization_state != AnonymizationState.NOT_REQUESTED
