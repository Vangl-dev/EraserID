import os
import subprocess
import sys
import time
from pathlib import Path

from PySide6.QtCore import (
    Qt,
    QSettings,
    Signal,
)
from PySide6.QtGui import (
    QGuiApplication,
    QPixmap,
    QPainter,
    QPen,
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
    QSplitter,
    QGroupBox,
    QToolButton,
    QTextEdit,
    QSizePolicy,
    QGridLayout,
)

from resources import resource_path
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
        self.setMinimumHeight(200)
        self.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding,
        )
        self._drag_hover = False

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(8)

        icon_label = QLabel()
        icon_path = resource_path("icon256.png")
        pixmap = QPixmap(icon_path)

        if not pixmap.isNull():
            scaled = pixmap.scaled(
                64,
                64,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            )
            icon_label.setPixmap(scaled)

        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)

        title = QLabel("EraserID")
        title.setAlignment(Qt.AlignCenter)
        font = title.font()
        font.setPointSize(font.pointSize() + 6)
        font.setBold(True)
        title.setFont(font)
        layout.addWidget(title)

        subtitle = QLabel(
            "Anonimização e preparação documental"
        )
        subtitle.setAlignment(Qt.AlignCenter)
        sub_font = subtitle.font()
        sub_font.setPointSize(
            sub_font.pointSize() + 1
        )
        subtitle.setFont(sub_font)
        layout.addWidget(subtitle)

        layout.addSpacing(12)

        instr_label = QLabel(
            "Selecione arquivos ou pasta"
        )
        instr_label.setAlignment(Qt.AlignCenter)
        instr_font = instr_label.font()
        instr_font.setBold(True)
        instr_label.setFont(instr_font)
        layout.addWidget(instr_label)

        instr_sub = QLabel(
            "Arraste e solte arquivos ou clique "
            "nos botões abaixo."
        )
        instr_sub.setAlignment(Qt.AlignCenter)
        instr_sub.setWordWrap(True)
        layout.addWidget(instr_sub)

        self.drop_label = instr_sub

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(
            QPainter.Antialiasing
        )

        palette = self.palette()
        color = palette.color(
            self.foregroundRole()
        )

        if self._drag_hover:
            pen = QPen(color, 2, Qt.SolidLine)
        else:
            pen = QPen(color, 2, Qt.DashLine)

        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)

        radius = 12
        margin = 4
        rect = self.rect().adjusted(
            margin, margin, -margin, -margin
        )
        painter.drawRoundedRect(
            rect, radius, radius
        )
        painter.end()

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._drag_hover = True
            self.update()

    def dragLeaveEvent(self, event):
        self._drag_hover = False
        self.update()

    def dropEvent(self, event):
        self._drag_hover = False
        self.update()

        arquivos = [
            url.toLocalFile()
            for url in event.mimeData().urls()
        ]

        self.drop_label.setText(
            "Selecionado:\n"
            + "\n".join(
                Path(a).name
                for a in arquivos[:5]
            )
            + (
                f"\n... e mais {len(arquivos) - 5}"
                if len(arquivos) > 5
                else ""
            )
        )

        self.arquivos_soltos.emit(arquivos)


class StatsWidget(QFrame):

    def __init__(self):
        super().__init__()
        self.setFrameShape(QFrame.StyledPanel)

        layout = QGridLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        header = QLabel("Estatísticas")
        header_font = header.font()
        header_font.setBold(True)
        header.setFont(header_font)
        layout.addWidget(header, 0, 0, 1, 2)

        self.stats = {}
        labels = [
            ("processados", "Arquivos processados"),
            ("markdowns", "Markdowns"),
            ("anonimizados", "Anonimizados"),
            ("yaml", "YAML"),
            ("tempo", "Tempo"),
        ]

        for i, (key, text) in enumerate(labels, 1):
            lbl = QLabel(text)
            val = QLabel("0")
            val.setAlignment(Qt.AlignRight)
            val_font = val.font()
            val_font.setBold(True)
            val.setFont(val_font)
            layout.addWidget(lbl, i, 0)
            layout.addWidget(val, i, 1)
            self.stats[key] = val

    def atualizar(
        self,
        processados=0,
        markdowns=0,
        anonimizados=0,
        yaml=0,
        tempo=0.0,
    ):
        self.stats["processados"].setText(
            str(processados)
        )
        self.stats["markdowns"].setText(
            str(markdowns)
        )
        self.stats["anonimizados"].setText(
            str(anonimizados)
        )
        self.stats["yaml"].setText(str(yaml))

        if tempo >= 60:
            m = int(tempo // 60)
            s = tempo % 60
            texto = f"{m}m {s:.0f}s"
        else:
            texto = f"{tempo:.1f}s"

        self.stats["tempo"].setText(texto)

    def limpar(self):
        for val in self.stats.values():
            val.setText("0")


class QueueWidget(QFrame):

    def __init__(self):
        super().__init__()
        self.setFrameShape(QFrame.StyledPanel)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        header = QLabel("Fila de Processamento")
        header_font = header.font()
        header_font.setBold(True)
        header.setFont(header_font)
        layout.addWidget(header)

        self.lista = QVBoxLayout()
        self.lista.setSpacing(2)
        layout.addLayout(self.lista)

        self.placeholder = QLabel(
            "Nenhum arquivo na fila"
        )
        self.placeholder.setAlignment(
            Qt.AlignCenter
        )
        self.lista.addWidget(self.placeholder)
        self.items = []

    def adicionar(self, nome):
        if self.placeholder.isVisible():
            self.placeholder.setVisible(False)

        item = QLabel(f"  {nome}")
        item.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed,
        )
        self.lista.addWidget(item)
        self.items.append(
            {"nome": nome, "label": item}
        )
        return len(self.items) - 1

    def concluir(self, idx):
        if idx < len(self.items):
            item = self.items[idx]
            item["label"].setText(
                f"  \u2713 {item['nome']}"
            )

    def erro(self, idx):
        if idx < len(self.items):
            item = self.items[idx]
            item["label"].setText(
                f"  \u2717 {item['nome']}"
            )

    def processando(self, idx):
        if idx < len(self.items):
            item = self.items[idx]
            item["label"].setText(
                f"  \u23f3 {item['nome']}"
            )

    def limpar(self):
        for item in self.items:
            item["label"].setVisible(False)

        self.items.clear()

        self.placeholder.setVisible(True)


class DetailsWidget(QFrame):

    def __init__(self):
        super().__init__()
        self.setFrameShape(QFrame.StyledPanel)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        self.toggle_btn = QToolButton()
        self.toggle_btn.setText(
            "  Detalhes  \u25bc"
        )
        self.toggle_btn.setCheckable(True)
        self.toggle_btn.setChecked(False)
        self.toggle_btn.clicked.connect(
            self._toggle
        )
        layout.addWidget(self.toggle_btn)

        self.content = QWidget()
        content_layout = QVBoxLayout(self.content)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setMaximumHeight(150)
        self.text_edit.setPlaceholderText(
            "Aguardando início do processamento."
        )
        content_layout.addWidget(self.text_edit)

        self.content.setVisible(False)
        layout.addWidget(self.content)

    def _toggle(self, checked):
        self.toggle_btn.setText(
            "  Detalhes  \u25bc"
            if not checked
            else "  Detalhes  \u25b2"
        )
        self.content.setVisible(checked)

    def adicionar_log(self, texto):
        self.text_edit.append(texto)

    def limpar(self):
        self.text_edit.clear()
        self.text_edit.setPlaceholderText(
            "Aguardando início do processamento."
        )


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.settings = QSettings(
            "VanglDev",
            "EraserID",
        )

        self.setWindowTitle("EraserID")
        self.setMinimumSize(700, 500)
        self.resize(900, 650)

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
        self._inicio_tempo = 0
        self._stats = {
            "processados": 0,
            "markdowns": 0,
            "anonimizados": 0,
            "yaml": 0,
        }
        self._queue_indices = {}

        self._build_ui()
        self._restaurar_configuracoes()

    def _build_ui(self):
        root_layout = QHBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(
            Qt.Horizontal
        )
        root_layout.addWidget(splitter)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(16, 16, 8, 16)
        left_layout.setSpacing(12)

        self.drop_area = DropArea()
        self.drop_area.arquivos_soltos.connect(
            self._on_arquivos_soltos
        )
        left_layout.addWidget(self.drop_area)

        options_group = QGroupBox("Opções")
        options_layout = QVBoxLayout(options_group)
        options_layout.setSpacing(4)

        self.chk_md = QCheckBox(
            "Gerar Markdown original"
        )
        self.chk_md.setChecked(True)
        options_layout.addWidget(self.chk_md)

        self.chk_anon = QCheckBox(
            "Gerar Markdown anonimizado"
        )
        self.chk_anon.setChecked(True)
        options_layout.addWidget(self.chk_anon)

        self.chk_yaml = QCheckBox(
            "Gerar YAML"
        )
        self.chk_yaml.setChecked(True)
        options_layout.addWidget(self.chk_yaml)

        left_layout.addWidget(options_group)

        pasta_group = QGroupBox("Pasta de saída")
        pasta_layout = QHBoxLayout(pasta_group)

        self.lbl_saida = QLabel(
            "Documentos/EraserID"
        )
        self.lbl_saida.setToolTip(
            str(self.pasta_saida)
        )
        self.lbl_saida.setWordWrap(True)
        pasta_layout.addWidget(self.lbl_saida, 1)

        btn_saida = QPushButton("Alterar...")
        btn_saida.setMaximumWidth(100)
        btn_saida.clicked.connect(
            self.alterar_pasta_saida
        )
        pasta_layout.addWidget(btn_saida)

        left_layout.addWidget(pasta_group)

        btns_layout = QHBoxLayout()

        btn_arquivo = QPushButton(
            "Adicionar Arquivos"
        )
        btn_arquivo.clicked.connect(
            self.selecionar_arquivo
        )
        btns_layout.addWidget(btn_arquivo)

        btn_pasta = QPushButton(
            "Adicionar Pasta"
        )
        btn_pasta.clicked.connect(
            self.selecionar_pasta
        )
        btns_layout.addWidget(btn_pasta)

        left_layout.addLayout(btns_layout)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setTextVisible(False)
        self.progress.setMinimumHeight(6)
        self.progress.setMaximumHeight(6)
        left_layout.addWidget(self.progress)

        self.status = QLabel("Pronto.")
        self.status.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(self.status)

        resultado_layout = QHBoxLayout()

        self.btn_copiar_md = QPushButton(
            "Copiar Markdown"
        )
        self.btn_copiar_md.clicked.connect(
            self.copiar_markdown
        )
        self.btn_copiar_md.setVisible(False)
        resultado_layout.addWidget(
            self.btn_copiar_md
        )

        self.btn_copiar_anon = QPushButton(
            "Copiar Markdown Anonimizado"
        )
        self.btn_copiar_anon.clicked.connect(
            self.copiar_anonimizado
        )
        self.btn_copiar_anon.setVisible(False)
        resultado_layout.addWidget(
            self.btn_copiar_anon
        )

        self.btn_abrir_pasta = QPushButton(
            "Abrir Pasta"
        )
        self.btn_abrir_pasta.clicked.connect(
            self.abrir_resultados
        )
        self.btn_abrir_pasta.setVisible(False)
        resultado_layout.addWidget(
            self.btn_abrir_pasta
        )

        left_layout.addLayout(resultado_layout)

        left_layout.addStretch()

        splitter.addWidget(left)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(8, 16, 16, 16)
        right_layout.setSpacing(12)

        self.stats_widget = StatsWidget()
        right_layout.addWidget(self.stats_widget)

        self.queue_widget = QueueWidget()
        right_layout.addWidget(self.queue_widget)

        self.details_widget = DetailsWidget()
        right_layout.addWidget(self.details_widget)

        right_layout.addStretch()

        splitter.addWidget(right)

        splitter.setSizes([480, 320])
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)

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

        self.lbl_saida.setText(nome)
        self.lbl_saida.setToolTip(
            str(self.pasta_saida)
        )

    def abrir_resultados(self):
        caminho = str(self.pasta_saida)

        if sys.platform == "win32":
            os.startfile(caminho)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", caminho])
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

    def _preparar_processamento(self, nomes):
        self.status.setText("Convertendo...")

        self.progress.setVisible(True)
        self.progress.setRange(0, len(nomes))
        self.progress.setValue(0)

        self._ocultar_botoes_resultado()

        self._stats = {
            "processados": 0,
            "markdowns": 0,
            "anonimizados": 0,
            "yaml": 0,
        }

        self._inicio_tempo = time.time()

        self.stats_widget.limpar()
        self.queue_widget.limpar()
        self.details_widget.limpar()

        self._queue_indices = {}

        for nome in nomes:
            idx = self.queue_widget.adicionar(
                nome
            )
            self._queue_indices[nome] = idx

    def _iniciar_worker_arquivo(self, arquivo):
        nome = Path(arquivo).name
        self._preparar_processamento([nome])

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
        self.worker.erro.connect(self._on_erro)
        self.worker.finished.connect(
            self._on_finalizado
        )

        self.worker.start()

    def _iniciar_worker_pasta(self, pasta):
        self.status.setText("Escaneando pasta...")

        extensoes = {
            ".pdf",
            ".docx",
            ".odt",
            ".txt",
            ".html",
            ".htm",
        }

        p = Path(pasta)
        nomes = sorted(
            f.name
            for f in p.rglob("*")
            if f.is_file()
            and f.suffix.lower() in extensoes
        )

        if not nomes:
            self.status.setText(
                "Nenhum documento encontrado na pasta."
            )
            return

        self._preparar_processamento(nomes)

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
        self.worker.erro.connect(self._on_erro)
        self.worker.finished.connect(
            self._on_finalizado
        )

        self.worker.start()

    def _iniciar_worker_lote(self, arquivos):
        nomes = [
            Path(a).name for a in arquivos
        ]
        self._preparar_processamento(nomes)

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
        self.worker.erro.connect(self._on_erro)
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
            f"Arquivo {atual} de {total}: {nome}"
        )

        if nome in self._queue_indices:
            idx = self._queue_indices[nome]
            self.queue_widget.processando(idx)

        elapsed = time.time() - self._inicio_tempo
        self.stats_widget.atualizar(
            processados=atual - 1,
            tempo=elapsed,
        )

    def _on_resultado_arquivo(self, resultado):
        self._ultimo_resultado = resultado

        elapsed = (
            time.time() - self._inicio_tempo
        )

        self.progress.setVisible(False)

        md_count = (
            1 if "markdown" in resultado else 0
        )
        anon_count = (
            1 if "anon" in resultado else 0
        )
        yaml_count = (
            1 if "yaml" in resultado else 0
        )

        self.stats_widget.atualizar(
            processados=1,
            markdowns=md_count,
            anonimizados=anon_count,
            yaml=yaml_count,
            tempo=elapsed,
        )

        nome = list(self._queue_indices.keys())[0]
        self.queue_widget.concluir(0)

        self.details_widget.adicionar_log(
            f"Processado: {nome}"
        )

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
        elapsed = (
            time.time() - self._inicio_tempo
        )

        self.progress.setVisible(False)

        self.stats_widget.atualizar(
            processados=resultado["processados"],
            markdowns=resultado["processados"],
            anonimizados=resultado["processados"],
            yaml=resultado["processados"],
            tempo=elapsed,
        )

        for item in self.queue_widget.items:
            if (
                "\u23f3" in item["label"].text()
            ):
                self.queue_widget.erro(
                    self.queue_widget.items.index(
                        item
                    )
                )

        self.status.setText(
            f"\u2713 Processamento concluído\n\n"
            f"Arquivos processados: "
            f"{resultado['processados']}\n\n"
            f"Erros: {resultado['erros']}"
        )

        self._mostrar_botoes_resultado()

    def _on_erro(self, mensagem):
        self.progress.setVisible(False)

        for item in self.queue_widget.items:
            if (
                "\u23f3" in item["label"].text()
            ):
                self.queue_widget.erro(
                    self.queue_widget.items.index(
                        item
                    )
                )

        self.details_widget.adicionar_log(
            f"Erro: {mensagem}"
        )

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
