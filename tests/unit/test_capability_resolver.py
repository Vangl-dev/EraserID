import pytest
from pathlib import Path

from src.resolver.capability_resolver import (
    CapabilityResolver,
    NoConnectorFound,
    PolicyViolation,
)
from src.registries.connector_registry import ConnectorRegistry
from src.policies.policy_engine import PolicyEngine
from src.policies.remote_prohibition import RemoteProhibitionPolicy
from src.core.capabilities import Capability
from src.core.models.document import DocumentResult


class MockConnector:
    def __init__(self, name, capabilities, file_ext=None):
        self._name = name
        self._caps = capabilities
        self._file_ext = file_ext

    @property
    def name(self):
        return self._name

    @property
    def capabilities(self):
        return self._caps

    def connect(self):
        return True

    def process(self, file_path, **kwargs):
        return DocumentResult(original_path=file_path, content="processed")

    def can_process(self, file_path):
        if self._file_ext:
            return file_path.suffix.lower() == self._file_ext
        return True

    def disconnect(self):
        pass


@pytest.fixture
def registry():
    reg = ConnectorRegistry()
    reg.register(
        "pymupdf",
        MockConnector("PyMuPDF", {Capability.PDF, Capability.MARKDOWN}, ".pdf"),
    )
    reg.register(
        "markitdown",
        MockConnector("MarkItDown", {Capability.DOCX, Capability.MARKDOWN}, ".docx"),
    )
    reg.register(
        "remote",
        MockConnector("RemoteService", {Capability.MARKDOWN, Capability.REMOTE}),
    )
    return reg


@pytest.fixture
def policy_engine():
    return PolicyEngine()


@pytest.fixture
def resolver(registry, policy_engine):
    return CapabilityResolver(registry, policy_engine)


class TestCapabilityResolver:
    def test_resolve_pdf(self, resolver):
        connector = resolver.resolve({Capability.PDF}, Path("test.pdf"))
        assert connector.name == "PyMuPDF"

    def test_resolve_docx(self, resolver):
        connector = resolver.resolve({Capability.DOCX}, Path("test.docx"))
        assert connector.name == "MarkItDown"

    def test_resolve_markdown_any(self, resolver):
        connector = resolver.resolve({Capability.MARKDOWN}, Path("test.pdf"))
        assert connector.name == "PyMuPDF"

    def test_no_connector_found(self, resolver):
        with pytest.raises(NoConnectorFound):
            resolver.resolve({Capability.OCR_ADVANCED})

    def test_policy_rejects_remote(self, registry):
        engine = PolicyEngine()
        engine.add_policy(RemoteProhibitionPolicy())
        resolver = CapabilityResolver(registry, engine)
        with pytest.raises(PolicyViolation):
            resolver.resolve({Capability.MARKDOWN, Capability.REMOTE})

    def test_resolve_prefers_local(self, registry):
        engine = PolicyEngine()
        resolver = CapabilityResolver(registry, engine)
        connector = resolver.resolve({Capability.MARKDOWN})
        assert connector.name != "RemoteService"
