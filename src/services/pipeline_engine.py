from pathlib import Path

from src.core.interfaces.workflow import Workflow
from src.core.models.document import DocumentResult
from src.resolver.capability_resolver import CapabilityResolver
from src.registries.exporter_registry import ExporterRegistry
from src.services.event_bus import EventBus, EventType


class PipelineEngine:
    def __init__(
        self,
        resolver: CapabilityResolver,
        exporter_registry: ExporterRegistry,
        event_bus: EventBus,
    ):
        self._resolver = resolver
        self._exporters = exporter_registry
        self._events = event_bus

    def execute(
        self,
        workflow: Workflow,
        file_path: Path,
        config: dict,
    ) -> DocumentResult:
        if "exports" not in config:
            raise ValueError(
                "Configuração inválida: chave 'exports' não encontrada. "
                "Use o formato: {'exports': {'markdown': True, ...}}"
            )

        self._events.emit(
            EventType.PIPELINE_STARTED,
            {"workflow": workflow.name, "file": file_path.name},
            source="PipelineEngine",
        )

        connector = self._resolver.resolve(
            required_capabilities=workflow.required_capabilities,
            file_path=file_path,
        )

        connector.connect()

        try:
            result = connector.process(file_path)

            self._events.emit(
                EventType.DOCUMENT_PROCESSED,
                {"file": file_path.name, "connector": connector.name},
                source="PipelineEngine",
            )

            output_path = config.get("output_path", Path("output"))

            for format_name, should_export in config.get("exports", {}).items():
                if should_export and format_name in self._exporters.list_all():
                    exporter = self._exporters.get(format_name)
                    exporter.export(result, output_path)

            self._events.emit(
                EventType.PIPELINE_COMPLETED,
                {"workflow": workflow.name, "file": file_path.name},
                source="PipelineEngine",
            )

            return result

        except Exception as e:
            self._events.emit(
                EventType.PIPELINE_FAILED,
                {"error": str(e), "file": file_path.name},
                source="PipelineEngine",
            )
            raise

        finally:
            connector.disconnect()
