import logging
import os
import time
from pathlib import Path

from src.core.interfaces.workflow import Workflow
from src.core.models.document import DocumentResult, AnonymizationState
from src.core.capabilities import Capability
from src.resolver.capability_resolver import CapabilityResolver
from src.registries.connector_registry import ConnectorRegistry
from src.registries.exporter_registry import ExporterRegistry
from src.services.event_bus import EventBus, EventType

DEBUG_ENABLED = os.environ.get("ERASERID_DEBUG_ANONYMIZATION", "").lower() in (
    "1",
    "true",
    "yes",
)
logger = logging.getLogger("eraserid.pipeline")


class PipelineEngine:
    def __init__(
        self,
        connector_registry: ConnectorRegistry,
        resolver: CapabilityResolver,
        exporter_registry: ExporterRegistry,
        event_bus: EventBus,
    ):
        self._connectors = connector_registry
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

        start_time = time.time()

        try:
            result = self._run_conversion(file_path)

            original_content = result.content

            if config.get("exports", {}).get("anonymized", False):
                result = self._run_anonymization(result)

            self._export(result, config)

            processing_time = time.time() - start_time
            self._save_quality_report(
                file_path, original_content, result, config, processing_time
            )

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

    def _run_conversion(self, file_path: Path) -> DocumentResult:
        connector = self._resolver.resolve(
            required_capabilities={Capability.MARKDOWN},
            file_path=file_path,
        )

        connector.connect()
        try:
            result = connector.process(file_path)
            self._events.emit(
                EventType.DOCUMENT_PROCESSED,
                {
                    "file": file_path.name,
                    "connector": connector.name,
                    "step": "conversion",
                },
                source="PipelineEngine",
            )
            return result
        finally:
            connector.disconnect()

    def _run_anonymization(self, result: DocumentResult) -> DocumentResult:
        anonymizers = self._connectors.list_by_capability(Capability.ANONYMIZATION)

        if DEBUG_ENABLED:
            logger.debug(
                "[Pipeline] Iniciando anonimização com %d connectors",
                len(anonymizers),
            )
            logger.debug(
                "[Pipeline] Texto entrada: %d chars, preview: %.200s...",
                len(result.content),
                result.content[:200],
            )

        if not anonymizers:
            return DocumentResult(
                original_path=result.original_path,
                content=result.content,
                metadata=result.metadata,
                anonymization_state=AnonymizationState.NOT_REQUESTED,
                mapping=None,
                metrics=result.metrics,
            )

        current = result

        for anonymizer in anonymizers:
            if DEBUG_ENABLED:
                logger.debug("[Pipeline] Executando: %s", anonymizer.name)
            anonymizer.connect()
            try:
                current = anonymizer.process(
                    current.original_path,
                    content=current.content,
                    mapping=current.mapping or {},
                )
                self._events.emit(
                    EventType.DOCUMENT_PROCESSED,
                    {
                        "file": current.original_path.name,
                        "connector": anonymizer.name,
                        "step": "anonymization",
                    },
                    source="PipelineEngine",
                )
            finally:
                anonymizer.disconnect()

        if DEBUG_ENABLED:
            logger.debug(
                "[Pipeline] Anonimização concluída: %d chars, mapping com %d chaves",
                len(current.content),
                len(current.mapping) if current.mapping else 0,
            )

        return current

    def _export(self, result: DocumentResult, config: dict) -> None:
        output_path = config.get("output_path", Path("output"))

        for format_name, should_export in config.get("exports", {}).items():
            if should_export and format_name in self._exporters.list_all():
                exporter = self._exporters.get(format_name)
                exporter.export(result, output_path)

    def _save_quality_report(
        self,
        file_path: Path,
        original_content: str,
        result: DocumentResult,
        config: dict,
        processing_time: float,
    ) -> None:
        """Salva relatório de qualidade após processamento."""
        from src.quality.quality_evaluator import QualityEvaluator

        output_path = config.get("output_path", Path("output"))
        evaluator = QualityEvaluator()

        anonymized_content = result.content
        metadata = result.metadata

        metrics = evaluator.evaluate(
            original_content=original_content,
            anonymized_content=anonymized_content,
            metadata=metadata,
            document_name=file_path.stem,
        )

        metrics.conversion.processing_time = processing_time

        quality_path = output_path / f"{file_path.stem}_quality.json"
        evaluator.save_report(metrics, quality_path)

        self._save_validation_report(file_path, anonymized_content, metadata, config)

    def _save_validation_report(
        self,
        file_path: Path,
        anonymized_content: str,
        metadata: dict,
        config: dict,
    ) -> None:
        """Salva relatório de validação de segurança."""
        from src.validation.validation_engine import ValidationEngine

        output_path = config.get("output_path", Path("output"))
        validator = ValidationEngine()

        validation_result = validator.validate(
            anonymized_content=anonymized_content,
            metadata=metadata,
            document_name=file_path.stem,
        )

        validation_path = output_path / f"{file_path.stem}_validation.json"
        validator.save_report(validation_result, validation_path)
