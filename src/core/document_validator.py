from dataclasses import dataclass
from enum import Enum, auto


class DocumentQuality(Enum):
    VALID = auto()
    EMPTY = auto()
    NO_TEXT = auto()
    IMAGE_ONLY = auto()
    OCR_REQUIRED = auto()
    PROCESSING_ERROR = auto()


@dataclass(frozen=True)
class ValidationResult:
    quality: DocumentQuality
    message: str
    suggestions: list[str]


class DocumentValidator:
    MIN_CONTENT_LENGTH = 50

    def validate(self, content: str, file_path: str) -> ValidationResult:
        if not content or not content.strip():
            return ValidationResult(
                quality=DocumentQuality.EMPTY,
                message="Documento sem texto detectável",
                suggestions=[
                    "A conversão encontrou pouco ou nenhum texto",
                    "Este documento pode exigir OCR ou um mecanismo de conversão mais avançado",
                    "Verifique se o arquivo não está corrompido",
                ],
            )

        if len(content.strip()) < self.MIN_CONTENT_LENGTH:
            return ValidationResult(
                quality=DocumentQuality.NO_TEXT,
                message="Documento com pouco texto extraído",
                suggestions=[
                    "A conversão encontrou pouco ou nenhum texto",
                    "Este documento pode exigir OCR ou um mecanismo de conversão mais avançado",
                ],
            )

        if self._is_image_only(content):
            return ValidationResult(
                quality=DocumentQuality.IMAGE_ONLY,
                message="PDF composto apenas por imagens",
                suggestions=[
                    "Este documento pode exigir OCR ou um mecanismo de conversão mais avançado",
                ],
            )

        return ValidationResult(
            quality=DocumentQuality.VALID,
            message="Documento processado com sucesso",
            suggestions=[],
        )

    def _is_image_only(self, content: str) -> bool:
        text_ratio = sum(1 for c in content if c.isalpha()) / max(len(content), 1)
        return text_ratio < 0.3
