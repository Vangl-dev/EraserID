from src.policies.base import Policy
from src.core.interfaces.connector import Connector


class PolicyEngine:
    def __init__(self):
        self._policies: list[Policy] = []
        self._sort_key = None

    def add_policy(self, policy: Policy) -> None:
        self._policies.append(policy)

    def remove_policy(self, policy_name: str) -> None:
        self._policies = [p for p in self._policies if p.name != policy_name]

    def set_sort_key(self, key_fn) -> None:
        self._sort_key = key_fn

    def apply(self, connectors: list[Connector]) -> list[Connector]:
        approved = [
            c
            for c in connectors
            if all(p.evaluate(c) for p in self._policies)
        ]

        if self._sort_key and approved:
            approved.sort(key=self._sort_key)

        return approved

    def list_policies(self) -> list[str]:
        return [p.name for p in self._policies]
