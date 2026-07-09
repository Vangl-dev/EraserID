from dataclasses import dataclass
from enum import Enum, auto


class DocumentQuality(Enum):
    VALID = auto()
    EMPTY = auto()
    NO_TEXT = auto()
    IMAGE_ONLY = auto()
    OCR_REQUIRED = auto()
    PROCESSING_ERROR = auto()


class ConversionQuality(Enum):
    EXCELLENT = "Excelente"
    GOOD = "Boa"
    PARTIAL = "Parcial"
    INSUFFICIENT = "Insuficiente"
    FAILED = "Falhou"


@dataclass(frozen=True)
class ValidationResult:
    quality: DocumentQuality
    conversion_quality: ConversionQuality
    message: str
    suggestions: list[str]
    details: str = ""


class DocumentValidator:
    MIN_CONTENT_LENGTH = 50
    GOOD_CONTENT_LENGTH = 500
    EXCELLENT_CONTENT_LENGTH = 2000

    def validate(self, content: str, file_path: str) -> ValidationResult:
        if not content or not content.strip():
            return ValidationResult(
                quality=DocumentQuality.EMPTY,
                conversion_quality=ConversionQuality.FAILED,
                message="Documento sem texto detectável",
                suggestions=[
                    "A conversão encontrou pouco ou nenhum texto",
                    "Este documento pode exigir OCR ou um mecanismo de conversão mais avançado",
                    "Verifique se o arquivo não está corrompido",
                ],
                details="Nenhum texto foi extraído do documento. O arquivo pode ser uma imagem digitalizada sem camada de texto.",
            )

        if len(content.strip()) < self.MIN_CONTENT_LENGTH:
            return ValidationResult(
                quality=DocumentQuality.NO_TEXT,
                conversion_quality=ConversionQuality.INSUFFICIENT,
                message="Documento com pouco texto extraído",
                suggestions=[
                    "A conversão encontrou pouco ou nenhum texto",
                    "Este documento pode exigir OCR ou um mecanismo de conversão mais avançado",
                ],
                details=f"Apenas {len(content.strip())} caracteres foram extraídos. O documento pode conter apenas imagens ou ter layout complexo.",
            )

        if self._is_image_only(content):
            return ValidationResult(
                quality=DocumentQuality.IMAGE_ONLY,
                conversion_quality=ConversionQuality.INSUFFICIENT,
                message="PDF composto apenas por imagens",
                suggestions=[
                    "Este documento pode exigir OCR ou um mecanismo de conversão mais avançado",
                ],
                details="O conteúdo extraído contém poucos caracteres alfabéticos, indicando que o documento pode ser baseado em imagens.",
            )

        conversion_quality = self._classify_conversion(content)

        return ValidationResult(
            quality=DocumentQuality.VALID,
            conversion_quality=conversion_quality,
            message="Documento processado com sucesso",
            suggestions=[],
            details=self._build_details(content, conversion_quality),
        )

    def _is_image_only(self, content: str) -> bool:
        text_ratio = sum(1 for c in content if c.isalpha()) / max(len(content), 1)
        return text_ratio < 0.3

    def _classify_conversion(self, content: str) -> ConversionQuality:
        content_length = len(content.strip())

        if content_length >= self.EXCELLENT_CONTENT_LENGTH:
            return ConversionQuality.EXCELLENT
        elif content_length >= self.GOOD_CONTENT_LENGTH:
            return ConversionQuality.GOOD
        elif content_length >= self.MIN_CONTENT_LENGTH:
            return ConversionQuality.PARTIAL
        else:
            return ConversionQuality.INSUFFICIENT

    def _build_details(self, content: str, quality: ConversionQuality) -> str:
        content_length = len(content.strip())
        words = len(content.split())
        lines = content.count("\n") + 1

        base_info = f"Texto extraído: {content_length} caracteres, {words} palavras, {lines} linhas."

        if quality == ConversionQuality.EXCELLENT:
            return f"{base_info} Conversão de alta qualidade."
        elif quality == ConversionQuality.GOOD:
            return f"{base_info} Conversão com qualidade adequada."
        elif quality == ConversionQuality.PARTIAL:
            return f"{base_info} Conversão parcial - conteúdo pode estar incompleto."
        else:
            return f"{base_info} Conversão com qualidade insuficiente."
