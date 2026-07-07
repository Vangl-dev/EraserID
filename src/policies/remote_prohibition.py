from src.core.capabilities import Capability
from src.core.interfaces.connector import Connector


class RemoteProhibitionPolicy:
    @property
    def name(self) -> str:
        return "Proibição Remota"

    @property
    def description(self) -> str:
        return "Bloqueia connectors que enviam dados para serviços externos"

    def evaluate(self, connector: Connector) -> bool:
        return Capability.REMOTE not in connector.capabilities
