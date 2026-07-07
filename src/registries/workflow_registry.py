from src.core.interfaces.workflow import Workflow


class WorkflowRegistry:
    def __init__(self):
        self._workflows: dict[str, type[Workflow]] = {}

    def register(self, name: str, workflow_class: type[Workflow]) -> None:
        self._workflows[name] = workflow_class

    def get(self, name: str) -> Workflow:
        return self._workflows[name]()

    def list_all(self) -> list[str]:
        return list(self._workflows.keys())
