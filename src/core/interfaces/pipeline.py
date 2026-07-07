from typing import Protocol, runtime_checkable

from src.core.models.document import DocumentResult


@runtime_checkable
class PipelineStep(Protocol):
    @property
    def name(self) -> str: ...

    def execute(self, context: DocumentResult, **kwargs) -> DocumentResult: ...

    def can_execute(self, context: DocumentResult) -> bool: ...
