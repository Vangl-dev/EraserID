from typing import Callable

from src.core.capabilities import Capability
from src.core.interfaces.connector import Connector


class ConfirmationRequiredPolicy:
    def __init__(self, confirmation_callback: Callable[[str], bool]):
        self._confirm = confirmation_callback

    @property
    def name(self) -> str:
        return "Confirmação Obrigatória"

    @property
    def description(self) -> str:
        return "Pede confirmação antes de usar connectors remotos"

    def evaluate(self, connector: Connector) -> bool:
        if Capability.REMOTE not in connector.capabilities:
            return True
        return self._confirm(connector.name)
