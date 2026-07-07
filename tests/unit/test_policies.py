
from src.policies.local_preference import LocalPreferencePolicy
from src.policies.remote_prohibition import RemoteProhibitionPolicy
from src.policies.policy_engine import PolicyEngine
from src.core.capabilities import Capability


class MockConnector:
    def __init__(self, name, capabilities):
        self._name = name
        self._caps = capabilities

    @property
    def name(self):
        return self._name

    @property
    def capabilities(self):
        return self._caps


class TestLocalPreferencePolicy:
    def test_always_approves(self):
        policy = LocalPreferencePolicy()
        connector = MockConnector("remote", {Capability.REMOTE})
        assert policy.evaluate(connector) is True

    def test_sort_key_local_first(self):
        policy = LocalPreferencePolicy()
        local = MockConnector("local", set())
        remote = MockConnector("remote", {Capability.REMOTE})
        assert policy.sort_key(local) == 0
        assert policy.sort_key(remote) == 1


class TestRemoteProhibitionPolicy:
    def test_approves_local(self):
        policy = RemoteProhibitionPolicy()
        connector = MockConnector("local", set())
        assert policy.evaluate(connector) is True

    def test_rejects_remote(self):
        policy = RemoteProhibitionPolicy()
        connector = MockConnector("remote", {Capability.REMOTE})
        assert policy.evaluate(connector) is False


class TestPolicyEngine:
    def test_apply_filters_by_policies(self):
        engine = PolicyEngine()
        engine.add_policy(RemoteProhibitionPolicy())

        local = MockConnector("local", set())
        remote = MockConnector("remote", {Capability.REMOTE})

        result = engine.apply([local, remote])
        assert len(result) == 1
        assert result[0].name == "local"

    def test_empty_policies_approves_all(self):
        engine = PolicyEngine()
        local = MockConnector("local", set())
        remote = MockConnector("remote", {Capability.REMOTE})

        result = engine.apply([local, remote])
        assert len(result) == 2
