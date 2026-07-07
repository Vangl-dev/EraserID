from src.core.capabilities import Capability
from src.core.interfaces.connector import Connector


class ConnectorRegistry:
    def __init__(self):
        self._connectors: dict[str, Connector] = {}

    def register(self, name: str, connector: Connector) -> None:
        self._connectors[name] = connector

    def get(self, name: str) -> Connector:
        return self._connectors[name]

    def list_all(self) -> dict[str, Connector]:
        return dict(self._connectors)

    def list_by_capability(self, capability: Capability) -> list[Connector]:
        return [
            c
            for c in self._connectors.values()
            if capability in c.capabilities
        ]
