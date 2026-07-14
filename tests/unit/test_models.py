import pytest
from pathlib import Path

from src.core.models.document import DocumentResult, AnonymizationState


class TestDocumentResult:
    def test_create(self):
        doc = DocumentResult(
            original_path=Path("test.txt"),
            content="hello",
        )
        assert doc.original_path == Path("test.txt")
        assert doc.content == "hello"
        assert doc.anonymization_state == AnonymizationState.NOT_REQUESTED
        assert doc.anonymized is False
        assert doc.mapping is None

    def test_frozen(self):
        doc = DocumentResult(
            original_path=Path("test.txt"),
            content="hello",
        )
        with pytest.raises(AttributeError):
            doc.content = "modified"

    def test_with_mapping(self):
        doc = DocumentResult(
            original_path=Path("test.txt"),
            content="[CPF_001]",
            anonymization_state=AnonymizationState.PROCESSED_WITH_CHANGES,
            mapping={"CPF_001": "123.456.789-00"},
        )
        assert doc.anonymized is True
        assert doc.mapping["CPF_001"] == "123.456.789-00"

    def test_default_metadata(self):
        doc = DocumentResult(
            original_path=Path("test.txt"),
            content="hello",
        )
        assert doc.metadata == {}

    def test_anonymization_states(self):
        doc_not_requested = DocumentResult(
            original_path=Path("test.txt"),
            content="hello",
            anonymization_state=AnonymizationState.NOT_REQUESTED,
        )
        assert doc_not_requested.anonymized is False

        doc_no_changes = DocumentResult(
            original_path=Path("test.txt"),
            content="hello",
            anonymization_state=AnonymizationState.PROCESSED_NO_CHANGES,
        )
        assert doc_no_changes.anonymized is False

        doc_with_changes = DocumentResult(
            original_path=Path("test.txt"),
            content="[CPF_001]",
            anonymization_state=AnonymizationState.PROCESSED_WITH_CHANGES,
        )
        assert doc_with_changes.anonymized is True

        doc_failed = DocumentResult(
            original_path=Path("test.txt"),
            content="hello",
            anonymization_state=AnonymizationState.FAILED,
        )
        assert doc_failed.anonymized is False
