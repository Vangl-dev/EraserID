from src.core.capabilities import Capability
from src.core.interfaces.pipeline import PipelineStep


class OCRWorkflow:
    @property
    def name(self) -> str:
        return "ocr"

    @property
    def description(self) -> str:
        return "OCR + Conversão para Markdown"

    @property
    def required_capabilities(self) -> set[Capability]:
        return {Capability.OCR_ADVANCED, Capability.MARKDOWN}

    def build_steps(self) -> list[PipelineStep]:
        return []
