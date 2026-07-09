from pathlib import Path

from src.core.models.document import DocumentResult
from src.core.document_validator import DocumentValidator, DocumentQuality, ConversionQuality
from src.registries.workflow_registry import WorkflowRegistry
from src.services.pipeline_engine import PipelineEngine
from src.services.event_bus import EventBus, EventType


class ProcessingService:
    def __init__(
        self,
        pipeline_engine: PipelineEngine,
        workflow_registry: WorkflowRegistry,
        event_bus: EventBus,
    ):
        self._engine = pipeline_engine
        self._workflows = workflow_registry
        self._events = event_bus
        self._validator = DocumentValidator()

    def process_file(
        self,
        file_path: Path,
        workflow_name: str,
        config: dict,
    ) -> DocumentResult:
        workflow = self._workflows.get(workflow_name)
        result = self._engine.execute(workflow, file_path, config)

        validation = self._validator.validate(result.content, str(file_path))

        if validation.quality != DocumentQuality.VALID:
            erro_msg = validation.message
            if validation.suggestions:
                erro_msg += ". " + ". ".join(validation.suggestions[:2])
            self._events.emit(
                EventType.DOCUMENT_FAILED,
                {
                    "file": file_path.name,
                    "error": validation.message,
                    "suggestions": validation.suggestions,
                    "details": validation.details,
                    "conversion_quality": validation.conversion_quality.value,
                },
                source="ProcessingService",
            )
            raise ValueError(erro_msg)

        return result

    def process_batch(
        self,
        files: list[Path],
        workflow_name: str,
        config: dict,
    ) -> list[DocumentResult]:
        results = []
        total = len(files)

        for i, file_path in enumerate(files, 1):
            self._events.emit(
                EventType.PROGRESS_UPDATED,
                {"current": i, "total": total, "file": file_path.name},
                source="ProcessingService",
            )

            try:
                result = self.process_file(file_path, workflow_name, config)
                results.append(result)
            except Exception as e:
                self._events.emit(
                    EventType.DOCUMENT_FAILED,
                    {"file": file_path.name, "error": str(e)},
                    source="ProcessingService",
                )

        return results

    def list_workflows(self) -> list[str]:
        return self._workflows.list_all()
