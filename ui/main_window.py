import os
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import (
    Qt,
    QSettings,
    Signal,
)
from PySide6.QtGui import (
    QGuiApplication,
)
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QFrame,
    QCheckBox,
    QProgressBar,
)

from ui.workers import (
    WorkerArquivo,
    WorkerPasta,
    WorkerLote,
)


class DropArea(QFrame):

    arquivos_soltos = Signal(list)

    def __init__(self):
        super().__init__()

        self.setAcceptDrops(True)
        self.setFrameShape(QFrame.Box)
        self.setFrameShadow(QFrame.Plain)

        layout = QVBoxLayout(self)

        self.label = QLabel(
            "Arraste arquivos ou pastas aqui\n\n"
            "PDF \u2022 DOCX \u2022 ODT \u2022 TXT \u2022 HTML"
        )

        self.label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.label)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        arquivos = [
            url.toLocalFile()
            for url in event.mimeData().urls()
        ]

        self.label.setText(
            "Selecionado:\n\n"
            + "\n".join(arquivos[:5])
        )

        self.arquivos_soltos.emit(arquivos)


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.settings = QSettings(
            "VanglDev",
            "EraserID",
        )

        self.setWindowTitle("EraserID")
        self.resize(800, 600)

        pasta_salva = self.settings.value(
            "pasta_saida",
            str(
                Path.home()
                / "Documentos"
                / "EraserID"
            ),
        )

        self.pasta_saida = Path(pasta_salva)

        self.pasta_saida.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.worker = None

        self._ultimo_resultado = None

        layout = QVBoxLayout(self)

        self.drop_area = DropArea()

        self.drop_area.arquivos_soltos.connect(
            self._on_arquivos_soltos
        )

        layout.addWidget(self.drop_area)

        self.chk_md = QCheckBox(
            "Gerar Markdown original"
        )

        self.chk_md.setChecked(True)

        layout.addWidget(self.chk_md)

        self.chk_anon = QCheckBox(
            "Gerar Markdown anonimizado"
        )

        self.chk_anon.setChecked(True)

        layout.addWidget(self.chk_anon)

        self.chk_yaml = QCheckBox(
            "Gerar YAML"
        )

        self.chk_yaml.setChecked(True)

        layout.addWidget(self.chk_yaml)

        pasta_layout = QHBoxLayout()

        self.lbl_saida = QLabel(
            "\ud83d\udcc1 Documentos/EraserID"
        )

        self.lbl_saida.setToolTip(
            str(self.pasta_saida)
        )

        pasta_layout.addWidget(
            self.lbl_saida,
            1,
        )

        btn_saida = QPushButton(
            "Alterar..."
        )

        btn_saida.setMaximumWidth(120)

        btn_saida.clicked.connect(
            self.alterar_pasta_saida
        )

        pasta_layout.addWidget(
            btn_saida
        )

        layout.addLayout(
            pasta_layout
        )

        self.progress = QProgressBar()

        self.progress.setVisible(False)

        self.progress.setTextVisible(False)

        self.progress.setMinimumHeight(12)

        layout.addWidget(
            self.progress
        )

        btns_layout = QHBoxLayout()

        btn_arquivo = QPushButton(
            "Selecionar Arquivos"
        )

        btn_arquivo.clicked.connect(
            self.selecionar_arquivo
        )

        btns_layout.addWidget(btn_arquivo)

        btn_pasta = QPushButton(
            "Processar Pasta"
        )

        btn_pasta.clicked.connect(
            self.selecionar_pasta
        )

        btns_layout.addWidget(btn_pasta)

        layout.addLayout(btns_layout)

        self.status = QLabel("Pronto.")

        self.status.setAlignment(
            Qt.AlignCenter
        )

        layout.addWidget(self.status)

        self.resultado_layout = QHBoxLayout()

        self.btn_copiar_md = QPushButton(
            "\ud83d\udccb Copiar Markdown"
        )

        self.btn_copiar_md.clicked.connect(
            self.copiar_markdown
        )

        self.btn_copiar_md.setVisible(False)

        self.resultado_layout.addWidget(
            self.btn_copiar_md
        )

        self.btn_copiar_anon = QPushButton(
            "\ud83d\udccb Copiar Markdown Anonimizado"
        )

        self.btn_copiar_anon.clicked.connect(
            self.copiar_anonimizado
        )

        self.btn_copiar_anon.setVisible(False)

        self.resultado_layout.addWidget(
            self.btn_copiar_anon
        )

        self.btn_abrir_pasta = QPushButton(
            "\ud83d\udcc2 Abrir Pasta"
        )

        self.btn_abrir_pasta.clicked.connect(
            self.abrir_resultados
        )

        self.btn_abrir_pasta.setVisible(False)

        self.resultado_layout.addWidget(
            self.btn_abrir_pasta
        )

        layout.addLayout(
            self.resultado_layout
        )

        self._restaurar_configuracoes()

    def _restaurar_configuracoes(self):
        md = self.settings.value(
            "gerar_md", True, type=bool
        )

        anon = self.settings.value(
            "gerar_anon", True, type=bool
        )

        yaml = self.settings.value(
            "gerar_yaml", True, type=bool
        )

        self.chk_md.setChecked(md)
        self.chk_anon.setChecked(anon)
        self.chk_yaml.setChecked(yaml)

        self.chk_md.stateChanged.connect(
            self._salvar_configuracoes
        )

        self.chk_anon.stateChanged.connect(
            self._salvar_configuracoes
        )

        self.chk_yaml.stateChanged.connect(
            self._salvar_configuracoes
        )

    def _salvar_configuracoes(self):
        self.settings.setValue(
            "gerar_md",
            self.chk_md.isChecked(),
        )

        self.settings.setValue(
            "gerar_anon",
            self.chk_anon.isChecked(),
        )

        self.settings.setValue(
            "gerar_yaml",
            self.chk_yaml.isChecked(),
        )

    def alterar_pasta_saida(self):
        pasta = QFileDialog.getExistingDirectory(
            self,
            "Selecionar pasta de saída",
            str(self.pasta_saida),
        )

        if not pasta:
            return

        self.pasta_saida = Path(pasta)

        self.settings.setValue(
            "pasta_saida",
            str(self.pasta_saida),
        )

        nome = "/".join(
            self.pasta_saida.parts[-2:]
        )

        self.lbl_saida.setText(
            f"\ud83d\udcc1 {nome}"
        )

        self.lbl_saida.setToolTip(
            str(self.pasta_saida)
        )

    def abrir_resultados(self):
        caminho = str(self.pasta_saida)

        if sys.platform == "win32":
            os.startfile(caminho)

        elif sys.platform == "darwin":
            subprocess.Popen(
                ["open", caminho]
            )

        else:
            subprocess.Popen(
                ["xdg-open", caminho]
            )

    def selecionar_pasta(self):
        pasta = QFileDialog.getExistingDirectory(
            self,
            "Selecionar pasta para processamento",
        )

        if not pasta:
            return

        self._iniciar_worker_pasta(pasta)

    def selecionar_arquivo(self):
        arquivos, _ = (
            QFileDialog.getOpenFileNames(
                self,
                "Selecionar documentos",
            )
        )

        if not arquivos:
            return

        if len(arquivos) == 1:
            self._iniciar_worker_arquivo(
                arquivos[0]
            )
        else:
            self._iniciar_worker_lote(arquivos)

    def _iniciar_worker_arquivo(self, arquivo):
        self.status.setText("Convertendo...")

        self.progress.setVisible(True)

        self.progress.setRange(0, 0)

        self._ocultar_botoes_resultado()

        self.worker = WorkerArquivo(
            arquivo,
            gerar_md=self.chk_md.isChecked(),
            gerar_anon=self.chk_anon.isChecked(),
            gerar_yaml=self.chk_yaml.isChecked(),
            pasta_saida=self.pasta_saida,
        )

        self.worker.resultado.connect(
            self._on_resultado_arquivo
        )

        self.worker.erro.connect(
            self._on_erro
        )

        self.worker.finished.connect(
            self._on_finalizado
        )

        self.worker.start()

    def _iniciar_worker_pasta(self, pasta):
        self.status.setText("Processando pasta...")

        self.progress.setVisible(True)

        self.progress.setRange(0, 0)

        self._ocultar_botoes_resultado()

        self.worker = WorkerPasta(
            pasta,
            gerar_md=self.chk_md.isChecked(),
            gerar_anon=self.chk_anon.isChecked(),
            gerar_yaml=self.chk_yaml.isChecked(),
            pasta_saida=self.pasta_saida,
        )

        self.worker.progresso.connect(
            self._on_progresso
        )

        self.worker.resultado.connect(
            self._on_resultado_lote
        )

        self.worker.erro.connect(
            self._on_erro
        )

        self.worker.finished.connect(
            self._on_finalizado
        )

        self.worker.start()

    def _iniciar_worker_lote(self, arquivos):
        self.status.setText("Convertendo...")

        self.progress.setVisible(True)

        self.progress.setRange(0, 0)

        self._ocultar_botoes_resultado()

        self.worker = WorkerLote(
            arquivos,
            gerar_md=self.chk_md.isChecked(),
            gerar_anon=self.chk_anon.isChecked(),
            gerar_yaml=self.chk_yaml.isChecked(),
            pasta_saida=self.pasta_saida,
        )

        self.worker.progresso.connect(
            self._on_progresso
        )

        self.worker.resultado.connect(
            self._on_resultado_lote
        )

        self.worker.erro.connect(
            self._on_erro
        )

        self.worker.finished.connect(
            self._on_finalizado
        )

        self.worker.start()

    def _on_progresso(
        self, atual, total, nome
    ):
        self.progress.setRange(0, total)

        self.progress.setValue(atual)

        self.status.setText(
            f"Arquivo {atual} de {total}: "
            f"{nome}"
        )

    def _on_resultado_arquivo(self, resultado):
        self._ultimo_resultado = resultado

        self.progress.setVisible(False)

        mensagens = []

        if "markdown" in resultado:
            mensagens.append(
                "\u2713 Markdown criado"
            )

        if "anon" in resultado:
            mensagens.append(
                "\u2713 Markdown anonimizado"
            )

        if "yaml" in resultado:
            mensagens.append(
                "\u2713 YAML criado"
            )

        if not mensagens:
            mensagens.append(
                "\u2713 Processamento concluído"
            )

        self.status.setText(
            "\n".join(mensagens)
        )

        self._mostrar_botoes_resultado()

    def _on_resultado_lote(self, resultado):
        self.progress.setVisible(False)

        self.status.setText(
            f"\u2713 Processamento concluído\n\n"
            f"Arquivos processados: "
            f"{resultado['processados']}\n\n"
            f"Erros: {resultado['erros']}"
        )

        self._mostrar_botoes_resultado()

    def _on_erro(self, mensagem):
        self.progress.setVisible(False)

        self.status.setText(
            f"Erro:\n{mensagem}"
        )

    def _on_finalizado(self):
        self.worker = None

    def _mostrar_botoes_resultado(self):
        self.btn_copiar_md.setVisible(True)

        self.btn_copiar_anon.setVisible(
            self.chk_anon.isChecked()
        )

        self.btn_abrir_pasta.setVisible(True)

    def _ocultar_botoes_resultado(self):
        self.btn_copiar_md.setVisible(False)

        self.btn_copiar_anon.setVisible(False)

        self.btn_abrir_pasta.setVisible(False)

    def copiar_markdown(self):
        if not self._ultimo_resultado:
            return

        caminho = self._ultimo_resultado.get(
            "markdown"
        )

        if caminho:
            texto = Path(caminho).read_text(
                encoding="utf-8"
            )

            QGuiApplication.clipboard().setText(
                texto
            )

            self.status.setText(
                "\u2713 Markdown copiado para "
                "a área de transferência"
            )

    def copiar_anonimizado(self):
        if not self._ultimo_resultado:
            return

        caminho = self._ultimo_resultado.get(
            "anon"
        )

        if caminho:
            texto = Path(caminho).read_text(
                encoding="utf-8"
            )

            QGuiApplication.clipboard().setText(
                texto
            )

            self.status.setText(
                "\u2713 Markdown anonimizado "
                "copiado para a área de "
                "transferência"
            )

    def _on_arquivos_soltos(self, arquivos):
        if not arquivos:
            return

        eh_pasta = any(
            Path(a).is_dir() for a in arquivos
        )

        if eh_pasta:
            pasta = next(
                Path(a)
                for a in arquivos
                if Path(a).is_dir()
            )

            self._iniciar_worker_pasta(
                str(pasta)
            )

        elif len(arquivos) == 1:
            self._iniciar_worker_arquivo(
                arquivos[0]
            )

        else:
            self._iniciar_worker_lote(arquivos)

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.quit()
            self.worker.wait()

        event.accept()
