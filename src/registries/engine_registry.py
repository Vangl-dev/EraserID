from pathlib import Path

from src.engines.base import ConversionEngine


class EngineRegistry:
    """Catálogo de motores de conversão.

    Armazena e lista implementações de ConversionEngine disponíveis.
    Não resolve qual motor usar — essa é responsabilidade do
    CapabilityResolver ou de lógica específica do workflow.
    """

    def __init__(self):
        self._engines: dict[str, ConversionEngine] = {}

    def register(self, name: str, engine: ConversionEngine) -> None:
        self._engines[name] = engine

    def get(self, name: str) -> ConversionEngine:
        return self._engines[name]

    def list_all(self) -> dict[str, ConversionEngine]:
        return dict(self._engines)

    def find_for_file(self, file_path: Path) -> list[ConversionEngine]:
        """Encontra todos os motores capazes de processar o arquivo."""
        return [
            engine
            for engine in self._engines.values()
            if engine.can_convert(file_path)
        ]

    def list_formats(self) -> dict[str, set[str]]:
        """Retorna mapeamento de motor → formatos suportados."""
        return {
            name: engine.supported_formats
            for name, engine in self._engines.items()
        }
