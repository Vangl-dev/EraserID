from src.core.capabilities import Capability
from src.core.interfaces.pipeline import PipelineStep


class AnonymizationWorkflow:
    @property
    def name(self) -> str:
        return "anonymization"

    @property
    def description(self) -> str:
        return "Anonimiza dados sensíveis em documentos"

    @property
    def required_capabilities(self) -> set[Capability]:
        return {Capability.MARKDOWN, Capability.ANONYMIZATION}

    def build_steps(self) -> list[PipelineStep]:
        return []
