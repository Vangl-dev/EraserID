"""Janela de progresso independente para operações iniciadas pelo Dolphin."""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
)

STAGE_LABELS = {
    "redacting": "Protegendo dados pessoais...",
    "review": "Aguardando sua revisão...",
    "uploading": "Enviando documento...",
    "processing": "Processando na API MinerU...",
    "downloading": "Baixando resultado...",
    "converting": "Convertendo documento...",
    "chunk": "Processando...",
    "normalization": "Normalizando...",
    "anonymization": "Anonimizando...",
    "validation": "Validando...",
}

CONVERT_ONLY_WARNING = (
    "O PDF será enviado ao MinerU como está, sem tarja e sem revisão.\n\n"
    "Use só para documentos sem dados pessoais (livros, manuais, legislação). "
    "Nunca use em peças, processos ou documentos de clientes.\n\n"
    "O documento não tem dados pessoais?"
)


def confirm_convert_only(parent) -> bool:
    """Confirmação humana do envio sem tarja (DECISION-020)."""
    answer = QMessageBox.warning(
        parent, "Só converter, sem tarja", CONVERT_ONLY_WARNING,
        QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
    )
    return answer == QMessageBox.Yes


class ProcessingWorker(QThread):
    progress = Signal(str, dict)
    finished = Signal(bool, str, dict)

    def __init__(self, file_path: Path, output_dir: Path, mode: str, review_callback=None,
                 convert_only: bool = False) -> None:
        super().__init__()
        self._convert_only = convert_only
        self._file_path = file_path
        self._output_dir = output_dir
        self._mode = mode
        self._review_callback = review_callback
        self._output_paths: dict[str, str] = {}

    def _progress_callback(self, stage: str, data: dict) -> None:
        self.progress.emit(stage, data)

    def run(self) -> None:
        from src.document_pipeline.redact import RedactionLeakError

        try:
            if self._convert_only:
                self._run_convert_only()
            elif self._mode == "markdown":
                self._run_markdown()
            else:
                self._run_anonymize()
            self.finished.emit(True, "", self._output_paths)
        except RedactionLeakError as exc:
            # A conferência bloqueou: o usuário pode decidir que o PDF não tem dados pessoais.
            self.finished.emit(False, str(exc), {"can_convert_only": True})
        except Exception as exc:
            self.finished.emit(False, str(exc), {})

    def _run_convert_only(self) -> None:
        """PDF sem dados pessoais, confirmado pelo usuário: vai sem tarja (DECISION-020)."""
        from src.bootstrap import create_services

        create_services().process_file(self._file_path, "conversion", {
            "conversion_engine": "mineru",
            "convert_only": True,
            "exports": {"markdown": True, "anonymized": False},
            "output_path": self._output_dir,
            "progress_callback": self._progress_callback,
        })
        self._output_paths = {"markdown": str(self._output_dir / f"{self._file_path.stem}.md")}

    def _run_markdown(self) -> None:
        """Só o Markdown original, pelo pipeline oficial (SEC-010: DOCX fica local)."""
        from src.bootstrap import create_services

        create_services().process_file(self._file_path, "conversion", {
            "conversion_engine": "mineru",
            "exports": {"markdown": True, "anonymized": False},
            "output_path": self._output_dir,
            "progress_callback": self._progress_callback,
            "review_callback": self._review_callback,
        })
        self._output_paths = {"markdown": str(self._output_dir / f"{self._file_path.stem}.md")}

    def _run_anonymize(self) -> None:
        from src.bootstrap import create_services

        service = create_services()
        config = {
            "conversion_engine": "mineru",
            "exports": {"markdown": True, "anonymized": True},
            "diagnostics": True,  # grava o _validation.json
            "output_path": self._output_dir,
            "progress_callback": self._progress_callback,
            "review_callback": self._review_callback,
        }
        service.process_file(self._file_path, "anonymization", config)

        stem = self._file_path.stem
        self._output_paths = {
            "markdown": str(self._output_dir / f"{stem}.md"),
            "anonymized": str(self._output_dir / f"{stem}_anon.md"),
            "validation": str(self._output_dir / f"{stem}_validation.json"),
        }


class ProgressDialog(QDialog):
    def __init__(
        self, file_path: Path, output_dir: Path, mode: str, convert_only: bool = False
    ) -> None:
        super().__init__()
        self._file_path = file_path
        self._output_dir = output_dir
        self._mode = mode
        self._convert_only = convert_only
        self._worker: ProcessingWorker | None = None
        self._auto_close_timer = QTimer(self)
        self._auto_close_timer.setSingleShot(True)
        self._auto_close_timer.timeout.connect(self.accept)
        self._setup_ui()
        if convert_only and not confirm_convert_only(self):
            self._on_finished(False, "Nada foi enviado ao MinerU.", {})
            return
        self._start_processing()

    def _setup_ui(self) -> None:
        self.setWindowTitle("EraserID")
        self.setWindowFlags(
            Qt.Dialog | Qt.WindowStaysOnTopHint  # type: ignore[attr-defined]
        )
        self.setFixedWidth(420)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 20, 24, 20)

        title = QLabel("EraserID")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #111827;")
        layout.addWidget(title)

        self._label_file = QLabel(self._file_path.name)
        self._label_file.setStyleSheet("color: #6b7280; font-size: 13px;")
        self._label_file.setWordWrap(True)
        layout.addWidget(self._label_file)

        self._label_status = QLabel("Iniciando processamento...")
        self._label_status.setStyleSheet("font-size: 14px; color: #111827;")
        self._label_status.setWordWrap(True)
        layout.addWidget(self._label_status)

        self._label_hint = QLabel("Isso pode levar alguns minutos.")
        self._label_hint.setStyleSheet("color: #9ca3af; font-size: 12px;")
        layout.addWidget(self._label_hint)

        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 0)
        self._progress_bar.setFixedHeight(6)
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setStyleSheet(
            "QProgressBar { border: none; background: #e5e7eb; border-radius: 3px; }"
            "QProgressBar::chunk { background: #2563eb; border-radius: 3px; }"
        )
        layout.addWidget(self._progress_bar)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self._btn_convert_only = QPushButton("Só converter (sem tarja)")
        self._btn_convert_only.setToolTip(
            "Para documentos sem dados pessoais: envia o PDF ao MinerU sem tarja."
        )
        self._btn_convert_only.clicked.connect(self._on_convert_only)
        self._btn_convert_only.hide()
        btn_layout.addWidget(self._btn_convert_only)
        self._btn_close = QPushButton("Fechar")
        self._btn_close.setFixedWidth(80)
        self._btn_close.clicked.connect(self._on_close)
        self._btn_close.setEnabled(False)
        self._btn_close.setStyleSheet(
            "QPushButton { padding: 6px 16px; border: 1px solid #d1d5db; "
            "border-radius: 6px; background: white; color: #374151; }"
            "QPushButton:hover { background: #f3f4f6; }"
            "QPushButton:disabled { color: #9ca3af; }"
        )
        btn_layout.addWidget(self._btn_close)
        layout.addLayout(btn_layout)

    def _start_processing(self) -> None:
        from ui.review_dialog import ReviewBridge

        self._review_bridge = ReviewBridge(self)
        self._worker = ProcessingWorker(
            self._file_path, self._output_dir, self._mode,
            review_callback=self._review_bridge.callback,
            convert_only=self._convert_only,
        )
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _on_progress(self, stage: str, data: dict) -> None:
        label = STAGE_LABELS.get(stage, stage)
        if stage == "chunk" and data.get("total", 0) > 0:
            label = f"Processando faixa {data['current']}/{data['total']}..."
        if stage in ("ocr", "ocr_check"):
            verb = "Lendo" if stage == "ocr" else "Conferindo"
            label = f"{verb} página digitalizada {data.get('current', 0)} de {data.get('total', 0)}..."
        self._label_status.setText(label)

    def _on_finished(self, success: bool, message: str, output_paths: dict) -> None:
        self._progress_bar.setRange(0, 1)
        self._progress_bar.setValue(1 if success else 0)
        self._btn_close.setEnabled(True)

        if success:
            self._label_status.setText("Concluído!")
            self._label_status.setStyleSheet(
                "font-size: 14px; font-weight: bold; color: #16a34a;"
            )
            self._label_hint.setText(self._format_output(output_paths))
            self._label_hint.setStyleSheet("color: #374151; font-size: 12px;")
            self._auto_close_timer.start(4000)
        else:
            self._label_status.setText("Erro ao processar")
            self._label_status.setStyleSheet(
                "font-size: 14px; font-weight: bold; color: #dc2626;"
            )
            self._label_hint.setText(message)
            self._label_hint.setStyleSheet("color: #dc2626; font-size: 12px;")
            self._label_hint.setWordWrap(True)
            self._btn_convert_only.setVisible(bool(output_paths.get("can_convert_only")))

    def _on_convert_only(self) -> None:
        if not confirm_convert_only(self):
            return
        self._convert_only = True
        self._btn_convert_only.hide()
        self._btn_close.setEnabled(False)
        self._progress_bar.setRange(0, 0)
        self._label_status.setText("Enviando sem tarja...")
        self._label_status.setStyleSheet("font-size: 14px; color: #111827;")
        self._label_hint.setText("Isso pode levar alguns minutos.")
        self._label_hint.setStyleSheet("color: #9ca3af; font-size: 12px;")
        self._start_processing()

    def _format_output(self, paths: dict) -> str:
        parts = []
        if "markdown" in paths:
            parts.append(f"Markdown: {paths['markdown']}")
        if "anonymized" in paths:
            parts.append(f"Anonimizado: {paths['anonymized']}")
        return "\n".join(parts) if parts else "Arquivos salvos."

    def _on_close(self) -> None:
        if self._worker and self._worker.isRunning():
            self._worker.terminate()
            self._worker.wait(2000)
        self.accept()

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._worker and self._worker.isRunning():
            self._worker.terminate()
            self._worker.wait(2000)
        event.accept()


def _apply_palette(app: QApplication) -> None:
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(248, 249, 250))
    palette.setColor(QPalette.WindowText, QColor(17, 24, 39))
    palette.setColor(QPalette.Base, QColor(255, 255, 255))
    palette.setColor(QPalette.Text, QColor(17, 24, 39))
    palette.setColor(QPalette.Button, QColor(255, 255, 255))
    palette.setColor(QPalette.ButtonText, QColor(17, 24, 39))
    app.setPalette(palette)


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="eraserid-gui")
    parser.add_argument("file", help="Arquivo a processar.")
    parser.add_argument(
        "--markdown",
        action="store_true",
        default=False,
        help="Apenas converter para Markdown.",
    )
    parser.add_argument(
        "--anonymize",
        action="store_true",
        default=False,
        help="Converter e anonimizar (padrão).",
    )
    parser.add_argument(
        "--so-converter",
        action="store_true",
        default=False,
        help="PDF sem dados pessoais: enviar sem tarja, após confirmação na janela.",
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Diretório de saída.",
    )
    args = parser.parse_args(argv)

    file_path = Path(args.file).resolve()
    if not file_path.is_file():
        print(f"Erro: arquivo não encontrado: {file_path}", file=sys.stderr)
        return 1

    output_dir = Path(args.output).resolve() if args.output else file_path.parent
    mode = "markdown" if args.markdown else "anonymize"

    app = QApplication.instance() or QApplication(sys.argv)
    _apply_palette(app)  # type: ignore[arg-type]

    from PySide6.QtGui import QIcon
    from resources import resource_path

    app.setWindowIcon(QIcon(resource_path("icon.png")))

    dialog = ProgressDialog(file_path, output_dir, mode, convert_only=args.so_converter)
    dialog.show()
    app.exec()
    return 0


if __name__ == "__main__":
    sys.exit(main())
