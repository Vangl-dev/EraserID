import pytest

from src.registries.connector_registry import ConnectorRegistry
from src.core.capabilities import Capability


class TestConnectorRegistry:
    @pytest.fixture
    def registry(self):
        return ConnectorRegistry()

    def test_register_and_get(self, registry):
        class MockConnector:
            @property
            def name(self):
                return "mock"

            @property
            def capabilities(self):
                return {Capability.MARKDOWN}

        registry.register("mock", MockConnector())
        assert registry.get("mock").name == "mock"

    def test_list_all(self, registry):
        class MockConnector:
            @property
            def name(self):
                return "mock"

            @property
            def capabilities(self):
                return set()

        registry.register("mock1", MockConnector())
        registry.register("mock2", MockConnector())
        assert len(registry.list_all()) == 2

    def test_list_by_capability(self, registry):
        class MockConnector:
            def __init__(self, name, caps):
                self._name = name
                self._caps = caps

            @property
            def name(self):
                return self._name

            @property
            def capabilities(self):
                return self._caps

        registry.register(
            "md", MockConnector("md", {Capability.MARKDOWN})
        )
        registry.register(
            "ocr", MockConnector("ocr", {Capability.OCR_ADVANCED})
        )

        md_connectors = registry.list_by_capability(Capability.MARKDOWN)
        assert len(md_connectors) == 1
        assert md_connectors[0].name == "md"
