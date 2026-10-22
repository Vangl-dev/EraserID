"""Janela "Restaurar resposta da IA" (etapa 6).

A IA responde usando os placeholders ("[REQUERENTE_001] deve..."). Aqui o
usuário cola a resposta e, com o ``_mapa.yml`` do documento, recebe o texto com
os dados reais. Tudo acontece no computador.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from src.document_pipeline.restore import load_mapping, restore_ai_answer
from ui.design_system.colors import Colors


class RestoreDialog(QDialog):
    def __init__(self, parent=None, start_dir: Path | None = None):
        super().__init__(parent)
        self._start_dir = start_dir or Path.home()
        self._mapping_path: Path | None = None
        self.setWindowTitle("Restaurar resposta da IA")
        self.resize(760, 640)
        self._build()

    def _build(self) -> None:
        root = QVBoxLayout(self)
        intro = QLabel(
            "Cole a resposta da IA. Os placeholders ([REQUERENTE_001], [CPF_001]...) voltam a ser "
            "os dados reais, usando o mapa do documento. O resultado contém dados pessoais e "
            "fica só neste computador."
        )
        intro.setWordWrap(True)
        intro.setStyleSheet(f"color: {Colors.TextSecondary.name()};")
        root.addWidget(intro)

        row = QHBoxLayout()
        row.addWidget(QLabel("Mapa do documento:"))
        self._mapping_edit = QLineEdit()
        self._mapping_edit.setReadOnly(True)
        self._mapping_edit.setPlaceholderText("documento_mapa.yml (gerado com a opção YAML)")
        row.addWidget(self._mapping_edit, 1)
        choose = QPushButton("Escolher...")
        choose.clicked.connect(self._choose_mapping)
        row.addWidget(choose)
        root.addLayout(row)

        root.addWidget(QLabel("Resposta da IA:"))
        self._answer = QPlainTextEdit()
        root.addWidget(self._answer, 1)

        restore = QPushButton("Restaurar")
        restore.clicked.connect(self.restore)
        root.addWidget(restore)

        root.addWidget(QLabel("Resposta com os dados reais:"))
        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        root.addWidget(self._output, 1)

        self._message = QLabel("")
        self._message.setWordWrap(True)
        self._message.setStyleSheet(f"color: {Colors.Error.name()};")
        root.addWidget(self._message)

        buttons = QHBoxLayout()
        buttons.addStretch()
        for text, slot in (("Copiar", self.copy), ("Salvar...", self._save), ("Fechar", self.accept)):
            button = QPushButton(text)
            button.clicked.connect(slot)
            buttons.addWidget(button)
        root.addLayout(buttons)

    def _choose_mapping(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Escolher o mapa do documento", str(self._start_dir), "Mapa do EraserID (*_mapa.yml *.yml)")
        if path:
            self.set_mapping_path(Path(path))

    def _save(self) -> None:
        if not self.output_text():
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Salvar resposta restaurada", str(self._start_dir / "resposta_restaurada.md"),
            "Markdown (*.md);;Texto (*.txt)")
        if path:
            Path(path).write_text(self.output_text(), encoding="utf-8")

    # --- ações também usadas nos testes -------------------------------------

    def set_mapping_path(self, path: Path) -> None:
        self._mapping_path = Path(path)
        self._mapping_edit.setText(str(self._mapping_path))

    def set_answer(self, text: str) -> None:
        self._answer.setPlainText(text)

    def restore(self) -> None:
        self._message.setText("")
        self._output.setPlainText("")
        if self._mapping_path is None:
            self._message.setText(
                "Escolha o mapa do documento (_mapa.yml). Ele é gerado ao processar o documento "
                "com a opção \"YAML\" marcada.")
            return
        try:
            mapping = load_mapping(self._mapping_path)
        except (OSError, ValueError) as exc:
            self._message.setText(str(exc))
            return
        self._output.setPlainText(restore_ai_answer(self._answer.toPlainText(), mapping))

    def copy(self) -> None:
        if self.output_text():
            QApplication.clipboard().setText(self.output_text())

    def output_text(self) -> str:
        return self._output.toPlainText()

    def message(self) -> str:
        return self._message.text()
