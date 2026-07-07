from dataclasses import dataclass


@dataclass(frozen=True)
class AnonymizationMapping:
    entries: dict[str, str]
    counts: dict[str, int]
