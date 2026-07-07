from src.core.models.document import DocumentResult
from src.core.interfaces.connector import Connector


class ProviderStep:
    def __init__(self, connector: Connector):
        self._connector = connector

    @property
    def name(self) -> str:
        return f"Processar com {self._connector.name}"

    def execute(self, context: DocumentResult, **kwargs) -> DocumentResult:
        return self._connector.process(context.original_path, **kwargs)

    def can_execute(self, context: DocumentResult) -> bool:
        return self._connector.can_process(context.original_path)
