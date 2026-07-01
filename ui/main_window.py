import os
import sys
import subprocess
import time
from pathlib import Path

from PySide6.QtCore import Qt, QSettings, Signal
from PySide6.QtGui import QGuiApplication, QPixmap
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFileDialog,
    QFrame, QCheckBox, QSizePolicy
)

from resources import resource_path
from ui.workers import WorkerArquivo, WorkerPasta, WorkerLote
from ui.components import (
    CardWidget, PrimaryButton, SecondaryButton, StatusBarWidget,
    AboutDialog, fade_in, StatsWidget, QueueWidget, DetailsWidget
)
from ui.design_system import (
    Colors, get_font, CARD_RADIUS, SPACING_XL, MARGIN_L, MARGIN_XL
)


class DropArea(QFrame):
    arquivos_soltos = Signal(list)

    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.setMinimumHeight(400)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._drag_hover = False

        self.setStyleSheet(f"""
            QFrame#DropArea {{
                background-color: {Colors.Surface.name()};
                border: 1px solid {Colors.SurfaceBorder.name()};
                border-radius: {CARD_RADIUS}px;
            }}
            QFrame#DropArea:hover {{
                border-color: {Colors.PrimaryBorder.name()};
            }}
        """)
        self.setObjectName("DropArea")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(SPACING_XL)

        layout.addStretch(1)

        icon_label = QLabel()
        icon_path = resource_path("icon256.png")
        pixmap = QPixmap(icon_path)
        if not pixmap.isNull():
            scaled = pixmap.scaled(
                112, 112, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            icon_label.setPixmap(scaled)
        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)

        title = QLabel("EraserID")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(get_font(20, bold=True))
        title.setStyleSheet(f"color: {Colors.TextPrimary.name()};")
        layout.addWidget(title)

        subtitle = QLabel("Anonimização documental para IA e RAG")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(get_font(12))
        subtitle.setStyleSheet(f"color: {Colors.TextSecondary.name()};")
        layout.addWidget(subtitle)

        layout.addSpacing(32)

        instr_label = QLabel("Selecione arquivos ou pasta")
        instr_label.setAlignment(Qt.AlignCenter)
        instr_label.setFont(get_font(13, bold=True))
        layout.addWidget(instr_label)

        instr_sub = QLabel("Arraste e solte arquivos aqui\nou utilize os botões abaixo.")
        instr_sub.setAlignment(Qt.AlignCenter)
        instr_sub.setWordWrap(True)
        instr_sub.setStyleSheet(f"color: {Colors.TextSecondary.name()};")
        layout.addWidget(instr_sub)

        layout.addStretch(1)

        self.status_label = instr_sub

    def paintEvent(self, event):
        pass

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._drag_hover = True
            self.setStyleSheet(f"""
                QFrame#DropArea {{
                    background-color: {Colors.SurfaceHover.name()};
                    border: 2px solid {Colors.Primary.name()};
                    border-radius: {CARD_RADIUS}px;
                }}
            """)

    def dragLeaveEvent(self, event):
        self._drag_hover = False
        self.setStyleSheet(f"""
            QFrame#DropArea {{
                background-color: {Colors.Surface.name()};
                border: 1px solid {Colors.SurfaceBorder.name()};
                border-radius: {CARD_RADIUS}px;
            }}
            QFrame#DropArea:hover {{
                border-color: {Colors.PrimaryBorder.name()};
            }}
        """)

    def dropEvent(self, event):
        self._drag_hover = False
        self.dragLeaveEvent(event)

        arquivos = [url.toLocalFile() for url in event.mimeData().urls()]
        nomes = [Path(a).name for a in arquivos[:5]]
        texto = "Selecionado:\n" + "\n".join(nomes)
        if len(arquivos) > 5:
            texto += f"\n... e mais {len(arquivos) - 5}"
        
        self.status_label.setText(texto)
        self.arquivos_soltos.emit(arquivos)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("VanglDev", "EraserID")
        self.setWindowTitle("EraserID")
        self.setMinimumSize(900, 650)
        self.resize(1100, 750)

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {Colors.Background.name()};
                color: {Colors.TextPrimary.name()};
                font-family: {get_font().family()};
            }}
        """)

        pasta_salva = self.settings.value(
            "pasta_saida",
            str(Path.home() / "Documentos" / "EraserID"),
        )
        self.pasta_saida = Path(pasta_salva)
        self.pasta_saida.mkdir(parents=True, exist_ok=True)

        self.worker = None
        self._ultimo_resultado = None
        self._inicio_tempo = 0
        self._stats = {}
        self._queue_indices = {}

        self._build_ui()
        self._restaurar_configuracoes()

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # --- Header ---
        header = QWidget()
        header.setFixedHeight(64)
        header.setStyleSheet(f"""
            QWidget {{
                background-color: {Colors.Surface.name()};
                border-bottom: 1px solid {Colors.SurfaceBorder.name()};
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(MARGIN_XL, 0, MARGIN_XL, 0)
        
        icon_lbl = QLabel()
        pix = QPixmap(resource_path("icon.png")).scaled(24, 24, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        icon_lbl.setPixmap(pix)
        header_layout.addWidget(icon_lbl)
        
        title_lbl = QLabel("EraserID")
        title_lbl.setFont(get_font(14, bold=True))
        title_lbl.setStyleSheet(f"color: {Colors.TextPrimary.name()};")
        header_layout.addWidget(title_lbl)
        
        header_layout.addStretch()
        
        about_btn = SecondaryButton("Sobre", "help-about")
        about_btn.setFixedSize(80, 32)
        about_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TextMuted.name()};
                border: none;
                font-size: 10px;
            }}
            QPushButton:hover {{
                color: {Colors.TextPrimary.name()};
                background-color: transparent;
                border: none;
            }}
        """)
        about_btn.clicked.connect(self.show_about)
        header_layout.addWidget(about_btn)
        
        root_layout.addWidget(header)

        # --- Main Content ---
        content = QWidget()
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(MARGIN_XL, MARGIN_XL, MARGIN_XL, MARGIN_XL)
        content_layout.setSpacing(MARGIN_XL)

        # Left Panel
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(MARGIN_L)

        self.drop_area = DropArea()
        self.drop_area.arquivos_soltos.connect(self._on_arquivos_soltos)
        left_layout.addWidget(self.drop_area)

        # Options Card
        opt_card = CardWidget(title="Opções de Conversão")
        opt_layout = QVBoxLayout()
        opt_layout.setSpacing(12)
        
        self.chk_md = QCheckBox("Gerar Markdown original")
        self.chk_md.setChecked(True)
        self.chk_anon = QCheckBox("Gerar Markdown anonimizado")
        self.chk_anon.setChecked(True)
        self.chk_yaml = QCheckBox("Gerar YAML")
        self.chk_yaml.setChecked(True)
        
        opt_layout.addWidget(self.chk_md)
        opt_layout.addWidget(self.chk_anon)
        opt_layout.addWidget(self.chk_yaml)
        opt_card.layout.addLayout(opt_layout)
        left_layout.addWidget(opt_card)

        # Folder Card
        folder_card = CardWidget(title="Pasta de Saída")
        folder_layout = QHBoxLayout()
        folder_layout.setSpacing(16)
        
        self.lbl_saida = QLabel("Documentos/EraserID")
        self.lbl_saida.setWordWrap(True)
        self.lbl_saida.setStyleSheet(f"color: {Colors.TextSecondary.name()}; border: none;")
        folder_layout.addWidget(self.lbl_saida, 1)
        
        btn_saida = SecondaryButton("Alterar...", "folder")
        btn_saida.setFixedWidth(120)
        btn_saida.clicked.connect(self.alterar_pasta_saida)
        folder_layout.addWidget(btn_saida)
        folder_card.layout.addLayout(folder_layout)
        left_layout.addWidget(folder_card)

        # Action Buttons
        btns_layout = QHBoxLayout()
        btns_layout.setSpacing(16)
        
        btn_adicionar = PrimaryButton("Adicionar Arquivos", "document-open")
        btn_adicionar.clicked.connect(self.selecionar_arquivo)
        btns_layout.addWidget(btn_adicionar)

        btn_pasta = PrimaryButton("Adicionar Pasta", "folder-open")
        btn_pasta.clicked.connect(self.selecionar_pasta)
        btns_layout.addWidget(btn_pasta)
        
        left_layout.addLayout(btns_layout)

        # Results Card (Initially hidden)
        self.results_card = CardWidget(title="Resultados")
        self.results_card.setVisible(False)
        
        res_btns = QHBoxLayout()
        res_btns.setSpacing(12)
        
        self.btn_copiar_md = PrimaryButton("Copiar Markdown", "edit-copy")
        self.btn_copiar_md.clicked.connect(self.copiar_markdown)
        self.btn_copiar_anon = PrimaryButton("Copiar Anonimizado", "edit-copy")
        self.btn_copiar_anon.clicked.connect(self.copiar_anonimizado)
        self.btn_abrir_pasta = SecondaryButton("Abrir Pasta", "folder-open")
        self.btn_abrir_pasta.clicked.connect(self.abrir_resultados)
        
        res_btns.addWidget(self.btn_copiar_md)
        res_btns.addWidget(self.btn_copiar_anon)
        res_btns.addWidget(self.btn_abrir_pasta)
        self.results_card.layout.addLayout(res_btns)
        left_layout.addWidget(self.results_card)

        left_layout.addStretch()
        content_layout.addWidget(left, 3)

        # Right Panel
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(MARGIN_L)

        self.stats_widget = StatsWidget()
        right_layout.addWidget(self.stats_widget)

        self.queue_widget = QueueWidget()
        right_layout.addWidget(self.queue_widget)

        self.details_widget = DetailsWidget()
        right_layout.addWidget(self.details_widget)

        right_layout.addStretch()
        content_layout.addWidget(right, 1)

        root_layout.addWidget(content, 1)

        # --- Status Bar ---
        self.status_bar = StatusBarWidget()
        root_layout.addWidget(self.status_bar)

    def _restaurar_configuracoes(self):
        md = self.settings.value("gerar_md", True, type=bool)
        anon = self.settings.value("gerar_anon", True, type=bool)
        yaml = self.settings.value("gerar_yaml", True, type=bool)
        
        self.chk_md.setChecked(md)
        self.chk_anon.setChecked(anon)
        self.chk_yaml.setChecked(yaml)
        
        self.chk_md.stateChanged.connect(self._salvar_configuracoes)
        self.chk_anon.stateChanged.connect(self._salvar_configuracoes)
        self.chk_yaml.stateChanged.connect(self._salvar_configuracoes)

    def _salvar_configuracoes(self):
        self.settings.setValue("gerar_md", self.chk_md.isChecked())
        self.settings.setValue("gerar_anon", self.chk_anon.isChecked())
        self.settings.setValue("gerar_yaml", self.chk_yaml.isChecked())

    def show_about(self):
        AboutDialog(self).exec()

    def alterar_pasta_saida(self):
        pasta = QFileDialog.getExistingDirectory(
            self, "Selecionar pasta de saída", str(self.pasta_saida)
        )
        if not pasta:
            return
        self.pasta_saida = Path(pasta)
        self.settings.setValue("pasta_saida", str(self.pasta_saida))
        self.lbl_saida.setText("/".join(self.pasta_saida.parts[-2:]))

    def abrir_resultados(self):
        caminho = str(self.pasta_saida)
        if sys.platform == "win32":
            os.startfile(caminho)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", caminho])
        else:
            subprocess.Popen(["xdg-open", caminho])

    def selecionar_pasta(self):
        pasta = QFileDialog.getExistingDirectory(
            self, "Selecionar pasta"
        )
        if pasta:
            self._iniciar_worker_pasta(pasta)

    def selecionar_arquivo(self):
        arquivos, _ = QFileDialog.getOpenFileNames(
            self, "Selecionar documentos"
        )
        if not arquivos:
            return
        if len(arquivos) == 1:
            self._iniciar_worker_arquivo(arquivos[0])
        else:
            self._iniciar_worker_lote(arquivos)

    def _preparar_processamento(self, nomes):
        self.status_bar.set_status("⏳ Convertendo...", False)
        self.status_bar.set_progress(0, False)
        self._ocultar_botoes_resultado()
        self._stats = {}
        self._inicio_tempo = time.time()
        self.stats_widget.limpar()
        self.queue_widget.limpar()
        self.details_widget.limpar()
        self._queue_indices = {}
        
        for nome in nomes:
            idx = self.queue_widget.adicionar(nome)
            self._queue_indices[nome] = idx

    def _iniciar_worker_arquivo(self, arquivo):
        self._preparar_processamento([Path(arquivo).name])
        self.worker = WorkerArquivo(
            arquivo, 
            self.chk_md.isChecked(), 
            self.chk_anon.isChecked(), 
            self.chk_yaml.isChecked(), 
            self.pasta_saida
        )
        self.worker.resultado.connect(self._on_resultado_arquivo)
        self.worker.erro.connect(self._on_erro)
        self.worker.finished.connect(self._on_finalizado)
        self.worker.start()

    def _iniciar_worker_pasta(self, pasta):
        self.status_bar.set_status("⏳ Escaneando pasta...", False)
        extensoes = {".pdf", ".docx", ".odt", ".txt", ".html", ".htm"}
        p = Path(pasta)
        nomes = sorted(f.name for f in p.rglob("*") if f.is_file() and f.suffix.lower() in extensoes)
        if not nomes:
            self.status_bar.set_status("Nenhum documento encontrado.", True)
            return
        
        self._preparar_processamento(nomes)
        self.worker = WorkerPasta(
            pasta, 
            self.chk_md.isChecked(), 
            self.chk_anon.isChecked(), 
            self.chk_yaml.isChecked(), 
            self.pasta_saida
        )
        self.worker.progresso.connect(self._on_progresso)
        self.worker.resultado.connect(self._on_resultado_lote)
        self.worker.erro.connect(self._on_erro)
        self.worker.finished.connect(self._on_finalizado)
        self.worker.start()

    def _iniciar_worker_lote(self, arquivos):
        self._preparar_processamento([Path(a).name for a in arquivos])
        self.worker = WorkerLote(
            arquivos, 
            self.chk_md.isChecked(), 
            self.chk_anon.isChecked(), 
            self.chk_yaml.isChecked(), 
            self.pasta_saida
        )
        self.worker.progresso.connect(self._on_progresso)
        self.worker.resultado.connect(self._on_resultado_lote)
        self.worker.erro.connect(self._on_erro)
        self.worker.finished.connect(self._on_finalizado)
        self.worker.start()

    def _on_progresso(self, atual, total, nome):
        self.status_bar.set_status(f"Arquivo {atual} de {total}: {nome}", False)
        progress = int((atual / total) * 100)
        self.status_bar.set_progress(progress, True)
        
        if nome in self._queue_indices:
            self.queue_widget.processando(self._queue_indices[nome])
        
        elapsed = time.time() - self._inicio_tempo
        self.stats_widget.atualizar(processados=atual - 1, tempo=elapsed)

    def _on_resultado_arquivo(self, resultado):
        self._ultimo_resultado = resultado
        elapsed = time.time() - self._inicio_tempo
        
        md = 1 if "markdown" in resultado else 0
        anon = 1 if "anon" in resultado else 0
        yaml = 1 if "yaml" in resultado else 0
        
        self.stats_widget.atualizar(processados=1, markdowns=md, anonimizados=anon, yaml=yaml, tempo=elapsed)
        self.queue_widget.concluir(0)
        self.details_widget.adicionar_log(f"Processado: {list(self._queue_indices.keys())[0]}")
        
        self.status_bar.set_status("✔ Processamento concluído", False)
        self.status_bar.set_progress(100, True)
        self._mostrar_botoes_resultado()
        fade_in(self.results_card)

    def _on_resultado_lote(self, resultado):
        elapsed = time.time() - self._inicio_tempo
        self.stats_widget.atualizar(processados=resultado["processados"], tempo=elapsed)
        
        for i, item in enumerate(self.queue_widget.items):
            if item["label"].text().startswith("  ⏳"):
                self.queue_widget.erro(i)
        
        self.status_bar.set_status(f"✔ Concluído: {resultado['processados']} arquivos", False)
        self.status_bar.set_progress(100, True)
        self._mostrar_botoes_resultado()
        fade_in(self.results_card)

    def _on_erro(self, mensagem):
        self.status_bar.set_status("✗ Erro durante processamento", True)
        self.status_bar.set_progress(0, False)
        self.details_widget.adicionar_log(f"Erro: {mensagem}")

    def _on_finalizado(self):
        self.worker = None

    def _mostrar_botoes_resultado(self):
        self.results_card.setVisible(True)
        self.btn_copiar_anon.setVisible(self.chk_anon.isChecked())

    def _ocultar_botoes_resultado(self):
        self.results_card.setVisible(False)

    def copiar_markdown(self):
        if not self._ultimo_resultado:
            return
        caminho = self._ultimo_resultado.get("markdown")
        if caminho:
            QGuiApplication.clipboard().setText(
                Path(caminho).read_text(encoding="utf-8")
            )
            self.status_bar.set_status("✔ Markdown copiado", False)

    def copiar_anonimizado(self):
        if not self._ultimo_resultado:
            return
        caminho = self._ultimo_resultado.get("anon")
        if caminho:
            QGuiApplication.clipboard().setText(
                Path(caminho).read_text(encoding="utf-8")
            )
            self.status_bar.set_status("✔ Anonimizado copiado", False)

    def _on_arquivos_soltos(self, arquivos):
        if not arquivos:
            return
        eh_pasta = any(Path(a).is_dir() for a in arquivos)
        if eh_pasta:
            self._iniciar_worker_pasta(str(next(Path(a) for a in arquivos if Path(a).is_dir())))
        elif len(arquivos) == 1:
            self._iniciar_worker_arquivo(arquivos[0])
        else:
            self._iniciar_worker_lote(arquivos)

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.quit()
            self.worker.wait()
        event.accept()
