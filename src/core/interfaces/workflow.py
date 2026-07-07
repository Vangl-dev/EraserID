from typing import Protocol, runtime_checkable

from src.core.capabilities import Capability


@runtime_checkable
class Workflow(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def description(self) -> str: ...

    @property
    def required_capabilities(self) -> set[Capability]: ...

    def build_steps(self) -> list: ...
