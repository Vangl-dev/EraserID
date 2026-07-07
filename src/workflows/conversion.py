from src.core.capabilities import Capability
from src.core.interfaces.pipeline import PipelineStep


class ConversionWorkflow:
    @property
    def name(self) -> str:
        return "conversion"

    @property
    def description(self) -> str:
        return "Converte documentos para Markdown"

    @property
    def required_capabilities(self) -> set[Capability]:
        return {Capability.MARKDOWN}

    def build_steps(self) -> list[PipelineStep]:
        return []
