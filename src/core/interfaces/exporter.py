from typing import Protocol, runtime_checkable
from pathlib import Path

from src.core.models.document import DocumentResult


@runtime_checkable
class Exporter(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def output_format(self) -> str: ...

    def export(self, document: DocumentResult, output_path: Path) -> Path: ...
