from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class DocumentResult:
    original_path: Path
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    anonymized: bool = False
    mapping: dict[str, str] | None = None
