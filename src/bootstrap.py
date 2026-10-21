"""Bootstrap compartilhado entre CLI e GUI.

Evita importar PySide6 no contexto CLI.
"""

from src.connectors.local.pymupdf_connector import PyMuPDFConnector
from src.connectors.local.markitdown_connector import MarkItDownConnector
from src.connectors.local.libreoffice_connector import LibreOfficeConnector
from src.connectors.local.regex_connector import RegexConnector, SpacyConnector
from src.connectors.local.legal_context_recognizer import LegalContextRecognizer
from src.exporters.markdown_exporter import MarkdownExporter, AnonymizedMarkdownExporter
from src.exporters.yaml_exporter import YAMLExporter
from src.workflows.conversion import ConversionWorkflow
from src.workflows.anonymization import AnonymizationWorkflow
from src.registries.connector_registry import ConnectorRegistry
from src.registries.workflow_registry import WorkflowRegistry
from src.registries.exporter_registry import ExporterRegistry
from src.policies.policy_engine import PolicyEngine
from src.policies.local_preference import LocalPreferencePolicy
from src.resolver.capability_resolver import CapabilityResolver
from src.services.pipeline_engine import PipelineEngine
from src.services.processing_service import ProcessingService
from src.services.event_bus import EventBus


def create_services() -> ProcessingService:
    connector_registry = ConnectorRegistry()
    workflow_registry = WorkflowRegistry()
    exporter_registry = ExporterRegistry()

    connector_registry.register("pymupdf", PyMuPDFConnector())
    connector_registry.register("markitdown", MarkItDownConnector())
    connector_registry.register("libreoffice", LibreOfficeConnector())
    connector_registry.register("regex", RegexConnector())
    connector_registry.register("spacy", SpacyConnector())
    connector_registry.register("legal_context", LegalContextRecognizer())

    workflow_registry.register("conversion", ConversionWorkflow)
    workflow_registry.register("anonymization", AnonymizationWorkflow)

    exporter_registry.register("markdown", MarkdownExporter())
    exporter_registry.register("anonymized", AnonymizedMarkdownExporter())
    exporter_registry.register("yaml", YAMLExporter())

    policy_engine = PolicyEngine()
    policy_engine.add_policy(LocalPreferencePolicy())

    resolver = CapabilityResolver(connector_registry, policy_engine)
    event_bus = EventBus()
    pipeline_engine = PipelineEngine(
        connector_registry, resolver, exporter_registry, event_bus
    )

    return ProcessingService(pipeline_engine, workflow_registry, event_bus)
