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
            if config.get("conversion_engine") == "mineru":
                result = self._run_official_pipeline(file_path, config)
                self._events.emit(
                    EventType.PIPELINE_COMPLETED,
                    {"workflow": workflow.name, "file": file_path.name},
                    source="PipelineEngine",
                )
                return result

            result = self._run_conversion(file_path, config)

            original_content = result.content

            if config.get("exports", {}).get("anonymized", False):
                result = self._run_anonymization(result)

            self._export(result, config)

            processing_time = time.time() - start_time

            if config.get("diagnostics", False):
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

    def _run_official_pipeline(self, file_path: Path, config: dict) -> DocumentResult:
        """Orquestra a única pipeline MinerU oficial.

        As regras permanecem nos módulos especializados; este método apenas
        executa redact → convert → normalize → anonymize → validate → export.
        A tarja local acontece dentro do MinerUEngine, antes do envio; aqui a
        anonimização é uma segunda camada sobre o Markdown devolvido.
        """
        from src.document_pipeline.anonymize import anonymize_markdown, restore_placeholders
        from src.document_pipeline.normalize import normalize_markdown
        from src.document_pipeline.validate import save_validation_report, validate_markdown

        converted = self._run_conversion(file_path, config)
        progress = config.get("progress_callback")
        if converted.metadata.get("convert_only"):
            return self._save_converted_only(file_path, converted, config, progress)
        self._events.emit(EventType.DOCUMENT_PROCESSED,
                          {"file": file_path.name, "step": "normalization"},
                          source="PipelineEngine")
        if progress:
            progress("normalization", {})
        normalized_content = normalize_markdown(converted.content)
        normalized = DocumentResult(
            original_path=file_path, content=normalized_content,
            metadata=dict(converted.metadata), metrics=converted.metrics,
        )

        self._events.emit(EventType.DOCUMENT_PROCESSED,
                          {"file": file_path.name, "step": "anonymization"},
                          source="PipelineEngine")
        if progress:
            progress("anonymization", {})
        anon = anonymize_markdown(normalized_content, mapping=converted.mapping)
        state = (AnonymizationState.PROCESSED_WITH_CHANGES if anon.stats.get("total", 0)
                 else AnonymizationState.PROCESSED_NO_CHANGES)
        result = DocumentResult(
            original_path=file_path, content=anon.content,
            metadata={**normalized.metadata, "anonymization_stats": anon.stats},
            anonymization_state=state, mapping=anon.placeholders,
            metrics=normalized.metrics,
        )

        self._events.emit(EventType.DOCUMENT_PROCESSED,
                          {"file": file_path.name, "step": "validation"},
                          source="PipelineEngine")
        if progress:
            progress("validation", {})
        validation = validate_markdown(anon.content)
        output_dir = Path(config.get("output_path") or file_path.parent)
        output_dir.mkdir(parents=True, exist_ok=True)
        if config.get("exports", {}).get("markdown", True):
            # Markdown original: dados restaurados localmente a partir do mapeamento.
            original_content = restore_placeholders(normalized_content, converted.mapping)
            (output_dir / f"{file_path.stem}.md").write_text(original_content, encoding="utf-8")
        if config.get("exports", {}).get("anonymized", True):
            (output_dir / f"{file_path.stem}_anon.md").write_text(anon.content, encoding="utf-8")
        if config.get("exports", {}).get("yaml", False):
            # Mapa placeholder ↔ dado original: contém dados pessoais, fica só no computador.
            from src.exporters.yaml_exporter import YAMLExporter

            yaml_path = YAMLExporter().export(result, output_dir)
            if yaml_path:
                result.metadata["yaml_file"] = str(yaml_path)
        result.metadata["validation"] = validation.to_dict()
        if config.get("diagnostics", False):
            validation_path = output_dir / f"{file_path.stem}_validation.json"
            save_validation_report(validation, validation_path)
            result.metadata["validation_file"] = str(validation_path)
        result.metadata["output_dir"] = str(output_dir)
        return result

    def _save_converted_only(self, file_path: Path, converted: DocumentResult,
                             config: dict, progress) -> DocumentResult:
        """Só converter (DECISION-020): grava o Markdown normalizado, sem anonimização."""
        from src.document_pipeline.normalize import normalize_markdown

        if progress:
            progress("normalization", {})
        content = normalize_markdown(converted.content)
        output_dir = Path(config.get("output_path") or file_path.parent)
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / f"{file_path.stem}.md").write_text(content, encoding="utf-8")
        return DocumentResult(
            original_path=file_path, content=content,
            metadata={**converted.metadata, "output_dir": str(output_dir)},
            anonymization_state=AnonymizationState.NOT_REQUESTED,
            metrics=converted.metrics,
        )

    def _run_conversion(
        self, file_path: Path, config: dict | None = None
    ) -> DocumentResult:
        """Converte o documento pelo mecanismo configurado.

        MinerU é o caminho oficial usado pela interface. O caminho local é
        mantido temporariamente para compatibilidade com automações legadas
        enquanto a migração completa de normalização e validação é concluída.
        """
        if (config or {}).get("conversion_engine") == "mineru":
            from src.engines.mineru_engine import MinerUEngine

            mineru = MinerUEngine(
                review_callback=(config or {}).get("review_callback"),
                include_documents=(config or {}).get("mineru_documents", False),
                convert_only=(config or {}).get("convert_only", False),
                api_key=(config or {}).get("mineru_api_key"),
                api_url=(config or {}).get("mineru_api_url"),
                timeout=(config or {}).get("mineru_timeout", 60),
                progress_callback=(config or {}).get("progress_callback"),
            )
            if mineru.can_convert(file_path):
                result = mineru.convert(file_path)
                self._events.emit(
                    EventType.DOCUMENT_PROCESSED,
                    {"file": file_path.name, "connector": "MinerU", "step": "conversion"},
                    source="PipelineEngine",
                )
                return result

        from src.resolver.capability_resolver import NoConnectorFound

        try:
            connector = self._resolver.resolve(
                required_capabilities={Capability.MARKDOWN},
                file_path=file_path,
            )
        except NoConnectorFound as exc:
            raise ValueError(
                f"Formato não suportado: {file_path.suffix.lower() or '(sem extensão)'}. "
                "Salve o documento como PDF ou DOCX e tente de novo."
            ) from exc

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
            if not should_export or format_name not in self._exporters.list_all():
                continue

            if format_name == "anonymized":
                if result.anonymization_state not in (
                    AnonymizationState.PROCESSED_WITH_CHANGES,
                    AnonymizationState.PROCESSED_NO_CHANGES,
                ):
                    continue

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
        diag_path = output_path / "diagnostics"
        diag_path.mkdir(parents=True, exist_ok=True)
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

        quality_path = diag_path / "quality.json"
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
        diag_path = output_path / "diagnostics"
        diag_path.mkdir(parents=True, exist_ok=True)
        validator = ValidationEngine()

        validation_result = validator.validate(
            anonymized_content=anonymized_content,
            metadata=metadata,
            document_name=file_path.stem,
        )

        validation_path = diag_path / "validation.json"
        validator.save_report(validation_result, validation_path)
