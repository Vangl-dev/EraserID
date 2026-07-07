from typing import Protocol, runtime_checkable

from src.core.interfaces.connector import Connector


@runtime_checkable
class Policy(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def description(self) -> str: ...

    def evaluate(self, connector: Connector) -> bool: ...
