from pathlib import Path

from PySide6.QtCore import QThread, Signal

from src.services.processing_service import ProcessingService
from src.core.models.document import DocumentResult, AnonymizationState


class WorkerArquivo(QThread):
    resultado = Signal(dict)
    erro = Signal(str)

    def __init__(
        self,
        processing_service: ProcessingService,
        arquivo: str,
        config: dict,
    ):
        super().__init__()
        self._service = processing_service
        self._arquivo = arquivo
        self._config = config

    def run(self):
        try:
            file_path = Path(self._arquivo)
            resultado = self._service.process_file(
                file_path,
                self._config.get("workflow", "conversion"),
                self._config,
            )
            self.resultado.emit(self._to_dict(resultado))
        except Exception as e:
            self.erro.emit(str(e))

    def _to_dict(self, doc: DocumentResult) -> dict:
        result = {}
        exports = self._config.get("exports", {})
        if exports.get("markdown", True):
            result["markdown"] = str(doc.original_path)
        if exports.get("anonymized", True) and doc.anonymization_state != AnonymizationState.NOT_REQUESTED:
            result["anon"] = str(doc.original_path)
        if exports.get("yaml", True) and doc.mapping:
            result["yaml"] = str(doc.original_path)
        return result


class WorkerPasta(QThread):
    progresso = Signal(int, int, str)
    resultado = Signal(dict)
    erro = Signal(str)

    def __init__(
        self,
        processing_service: ProcessingService,
        pasta: str,
        config: dict,
    ):
        super().__init__()
        self._service = processing_service
        self._pasta = pasta
        self._config = config

    def run(self):
        try:
            pasta = Path(self._pasta)
            extensoes = {".pdf", ".docx", ".odt", ".txt", ".html", ".htm"}
            arquivos = sorted(
                f
                for f in pasta.rglob("*")
                if f.is_file() and f.suffix.lower() in extensoes
            )

            total = len(arquivos)
            processados = 0
            erros = 0

            for i, arquivo in enumerate(arquivos, 1):
                self.progresso.emit(i, total, arquivo.name)
                try:
                    self._service.process_file(
                        arquivo,
                        self._config.get("workflow", "conversion"),
                        self._config,
                    )
                    processados += 1
                except Exception:
                    erros += 1

            self.resultado.emit({"processados": processados, "erros": erros})
        except Exception as e:
            self.erro.emit(str(e))


class WorkerLote(QThread):
    progresso = Signal(int, int, str)
    resultado = Signal(dict)
    erro = Signal(str)

    def __init__(
        self,
        processing_service: ProcessingService,
        arquivos: list[str],
        config: dict,
    ):
        super().__init__()
        self._service = processing_service
        self._arquivos = arquivos
        self._config = config

    def run(self):
        try:
            total = len(self._arquivos)
            processados = 0
            erros = 0

            for i, arquivo in enumerate(self._arquivos, 1):
                self.progresso.emit(i, total, Path(arquivo).name)
                try:
                    self._service.process_file(
                        Path(arquivo),
                        self._config.get("workflow", "conversion"),
                        self._config,
                    )
                    processados += 1
                except Exception:
                    erros += 1

            self.resultado.emit({"processados": processados, "erros": erros})
        except Exception as e:
            self.erro.emit(str(e))
