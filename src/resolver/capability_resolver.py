from pathlib import Path

from src.core.capabilities import Capability
from src.core.interfaces.connector import Connector
from src.registries.connector_registry import ConnectorRegistry
from src.policies.policy_engine import PolicyEngine


class NoConnectorFound(Exception):
    pass


class PolicyViolation(Exception):
    pass


class CapabilityResolver:
    def __init__(
        self,
        connector_registry: ConnectorRegistry,
        policy_engine: PolicyEngine,
    ):
        self._registry = connector_registry
        self._policies = policy_engine

    def resolve(
        self,
        required_capabilities: set[Capability],
        file_path: Path | None = None,
    ) -> Connector:
        candidates = self._find_candidates(required_capabilities, file_path)

        if not candidates:
            raise NoConnectorFound(
                f"Nenhum connector para capabilities: {required_capabilities}"
            )

        approved = self._policies.apply(candidates)

        if not approved:
            raise PolicyViolation(
                "Nenhum connector aprovado pelas policies ativas"
            )

        return self._rank(approved)

    def _find_candidates(
        self,
        capabilities: set[Capability],
        file_path: Path | None,
    ) -> list[Connector]:
        result = []
        for connector in self._registry.list_all().values():
            if not capabilities.issubset(connector.capabilities):
                continue
            if file_path and not connector.can_process(file_path):
                continue
            result.append(connector)
        return result

    def _rank(self, connectors: list[Connector]) -> Connector:
        local = [
            c
            for c in connectors
            if Capability.REMOTE not in c.capabilities
        ]
        if local:
            return local[0]
        return connectors[0]
