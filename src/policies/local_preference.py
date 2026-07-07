from src.core.capabilities import Capability
from src.core.interfaces.connector import Connector


class LocalPreferencePolicy:
    @property
    def name(self) -> str:
        return "Preferência Local"

    @property
    def description(self) -> str:
        return "Prefere connectors locais quando disponíveis"

    def evaluate(self, connector: Connector) -> bool:
        return True

    def sort_key(self, connector: Connector) -> int:
        if Capability.REMOTE in connector.capabilities:
            return 1
        return 0
