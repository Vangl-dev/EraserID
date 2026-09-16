"""Pipeline oficial de normalização, anonimização e validação."""

from src.document_pipeline.anonymize import anonymize_markdown
from src.document_pipeline.normalize import normalize_markdown
from src.document_pipeline.validate import validate_markdown

__all__ = ["anonymize_markdown", "normalize_markdown", "validate_markdown"]
