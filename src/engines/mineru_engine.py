from pathlib import Path

from src.core.models.document import DocumentResult


class MinerUEngine:
    """Motor de conversão via MinerU (placeholder).

    Futuro motor para documentos complexos com layout avançado.
    Requer validação de viabilidade antes da implementação.

    Critérios de viabilidade:
    - Funcionamento offline
    - Tamanho aceitável do modelo
    - Performance em CPU
    - Licença compatível
    """

    @property
    def name(self) -> str:
        return "MinerU"

    @property
    def supported_formats(self) -> set[str]:
        return {".pdf"}

    def convert(self, file_path: Path) -> DocumentResult:
        raise NotImplementedError("MinerU engine não implementado")

    def can_convert(self, file_path: Path) -> bool:
        return False
