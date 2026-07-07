from typing import Protocol, runtime_checkable
from pathlib import Path

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult


@runtime_checkable
class Connector(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def capabilities(self) -> set[Capability]: ...

    def connect(self) -> bool: ...

    def process(self, file_path: Path, **kwargs) -> DocumentResult: ...

    def can_process(self, file_path: Path) -> bool: ...

    def disconnect(self) -> None: ...
