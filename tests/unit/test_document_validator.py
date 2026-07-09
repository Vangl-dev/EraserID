import pytest

from src.core.document_validator import DocumentValidator, DocumentQuality


class TestDocumentValidator:
    @pytest.fixture
    def validator(self):
        return DocumentValidator()

    def test_valid_document(self, validator):
        content = "Este é um documento válido com texto suficiente para ser processado corretamente pelo sistema."
        result = validator.validate(content, "test.txt")
        assert result.quality == DocumentQuality.VALID

    def test_empty_document(self, validator):
        result = validator.validate("", "test.txt")
        assert result.quality == DocumentQuality.EMPTY
        assert len(result.suggestions) > 0

    def test_whitespace_only(self, validator):
        result = validator.validate("   \n  \t  ", "test.txt")
        assert result.quality == DocumentQuality.EMPTY

    def test_short_content(self, validator):
        result = validator.validate("abc", "test.txt")
        assert result.quality == DocumentQuality.NO_TEXT

    def test_image_only_document(self, validator):
        content = "1234567890 " * 20  # Long content with mostly non-alpha characters
        result = validator.validate(content, "test.txt")
        assert result.quality == DocumentQuality.IMAGE_ONLY

    def test_suggestions_provided(self, validator):
        result = validator.validate("", "test.txt")
        assert len(result.suggestions) > 0
        assert any("texto" in s.lower() or "ocr" in s.lower() for s in result.suggestions)
