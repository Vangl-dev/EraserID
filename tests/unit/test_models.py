import pytest
from pathlib import Path

from src.core.models.document import DocumentResult


class TestDocumentResult:
    def test_create(self):
        doc = DocumentResult(
            original_path=Path("test.txt"),
            content="hello",
        )
        assert doc.original_path == Path("test.txt")
        assert doc.content == "hello"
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
            anonymized=True,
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
