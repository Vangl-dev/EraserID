import os
import sys
import subprocess
import time
from pathlib import Path

from PySide6.QtCore import Qt, QSettings
from PySide6.QtGui import QGuiApplication, QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFileDialog,
    QCheckBox,
)

from resources import resource_path
from ui.widgets.components import (
    CardWidget,
    PrimaryButton,
    SecondaryButton,
    StatusBarWidget,
    AboutDialog,
    fade_in,
    StatsWidget,
    ResultsTableWidget,
)
from ui.widgets.drop_area import DropArea
from ui.design_system.typography import get_font
from ui.design_system.spacing import MARGIN_L, MARGIN_XL
from ui.design_system.colors import Colors
from src.services.processing_service import ProcessingService


class MainWindow(QWidget):
    def __init__(self, processing_service: ProcessingService):
        super().__init__()
        self._processing_service = processing_service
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

        self._build_ui()
        self._restaurar_configuracoes()

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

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
        pix = QPixmap(resource_path("icon.png")).scaled(
            24, 24, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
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

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(MARGIN_XL, MARGIN_XL, MARGIN_XL, MARGIN_XL)
        content_layout.setSpacing(MARGIN_L)

        top_row = QWidget()
        top_layout = QHBoxLayout(top_row)
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.setSpacing(MARGIN_XL)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(MARGIN_L)

        self.drop_area = DropArea()
        self.drop_area.arquivos_soltos.connect(self._on_arquivos_soltos)
        left_layout.addWidget(self.drop_area)

        controls_row = QHBoxLayout()
        controls_row.setSpacing(16)

        opt_card = CardWidget(title="Opções de Conversão")
        opt_layout = QVBoxLayout()
        opt_layout.setSpacing(8)

        self.chk_md = QCheckBox("Markdown original")
        self.chk_md.setChecked(True)
        self.chk_anon = QCheckBox("Markdown anonimizado")
        self.chk_anon.setChecked(True)
        self.chk_yaml = QCheckBox("YAML")
        self.chk_yaml.setChecked(True)

        opt_layout.addWidget(self.chk_md)
        opt_layout.addWidget(self.chk_anon)
        opt_layout.addWidget(self.chk_yaml)
        opt_card.layout.addLayout(opt_layout)
        controls_row.addWidget(opt_card, 1)

        folder_card = CardWidget(title="Pasta de Saída")
        folder_layout = QVBoxLayout()
        folder_layout.setSpacing(8)

        self.lbl_saida = QLabel("Documentos/EraserID")
        self.lbl_saida.setWordWrap(True)
        self.lbl_saida.setStyleSheet(
            f"color: {Colors.TextSecondary.name()}; border: none;"
        )
        folder_layout.addWidget(self.lbl_saida)

        btn_saida = SecondaryButton("Alterar...", "folder")
        btn_saida.setFixedWidth(120)
        btn_saida.clicked.connect(self.alterar_pasta_saida)
        folder_layout.addWidget(btn_saida, 0, Qt.AlignLeft)
        folder_card.layout.addLayout(folder_layout)
        controls_row.addWidget(folder_card, 1)

        left_layout.addLayout(controls_row)

        btns_layout = QHBoxLayout()
        btns_layout.setSpacing(16)

        btn_adicionar = PrimaryButton("Adicionar Arquivos", "document-open")
        btn_adicionar.clicked.connect(self.selecionar_arquivo)
        btns_layout.addWidget(btn_adicionar)

        btn_pasta = PrimaryButton("Adicionar Pasta", "folder-open")
        btn_pasta.clicked.connect(self.selecionar_pasta)
        btns_layout.addWidget(btn_pasta)

        left_layout.addLayout(btns_layout)

        top_layout.addWidget(left, 3)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(MARGIN_L)

        self.stats_widget = StatsWidget()
        right_layout.addWidget(self.stats_widget)

        right_layout.addStretch()
        top_layout.addWidget(right, 1)

        content_layout.addWidget(top_row, 1)

        self.results_table = ResultsTableWidget()
        self.results_table.setVisible(False)
        content_layout.addWidget(self.results_table)

        self.results_card = CardWidget(title="Ações")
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
        content_layout.addWidget(self.results_card)

        root_layout.addWidget(content, 1)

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
        pasta = QFileDialog.getExistingDirectory(self, "Selecionar pasta")
        if pasta:
            self._iniciar_worker_pasta(pasta)

    def selecionar_arquivo(self):
        arquivos, _ = QFileDialog.getOpenFileNames(self, "Selecionar documentos")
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
        self.results_table.limpar()

    def _iniciar_worker_arquivo(self, arquivo):
        from ui.workers import WorkerArquivo

        self._preparar_processamento([Path(arquivo).name])
        config = {
            "workflow": "conversion",
            "exports": {
                "markdown": self.chk_md.isChecked(),
                "anonymized": self.chk_anon.isChecked(),
                "yaml": self.chk_yaml.isChecked(),
            },
            "output_path": self.pasta_saida,
        }
        self.worker = WorkerArquivo(
            self._processing_service,
            arquivo,
            config,
        )
        self.worker.resultado.connect(self._on_resultado_arquivo)
        self.worker.erro.connect(self._on_erro)
        self.worker.finished.connect(self._on_finalizado)
        self.worker.start()

    def _iniciar_worker_pasta(self, pasta):
        from ui.workers import WorkerPasta

        self.status_bar.set_status("⏳ Escaneando pasta...", False)
        extensoes = {".pdf", ".docx", ".odt", ".txt", ".html", ".htm"}
        p = Path(pasta)
        nomes = sorted(
            f.name
            for f in p.rglob("*")
            if f.is_file() and f.suffix.lower() in extensoes
        )
        if not nomes:
            self.status_bar.set_status("Nenhum documento encontrado.", True)
            return

        self._preparar_processamento(nomes)
        config = {
            "workflow": "conversion",
            "exports": {
                "markdown": self.chk_md.isChecked(),
                "anonymized": self.chk_anon.isChecked(),
                "yaml": self.chk_yaml.isChecked(),
            },
            "output_path": self.pasta_saida,
        }
        self.worker = WorkerPasta(
            self._processing_service,
            pasta,
            config,
        )
        self.worker.progresso.connect(self._on_progresso)
        self.worker.resultado.connect(self._on_resultado_lote)
        self.worker.erro.connect(self._on_erro)
        self.worker.finished.connect(self._on_finalizado)
        self.worker.start()

    def _iniciar_worker_lote(self, arquivos):
        from ui.workers import WorkerLote

        self._preparar_processamento([Path(a).name for a in arquivos])
        config = {
            "workflow": "conversion",
            "exports": {
                "markdown": self.chk_md.isChecked(),
                "anonymized": self.chk_anon.isChecked(),
                "yaml": self.chk_yaml.isChecked(),
            },
            "output_path": self.pasta_saida,
        }
        self.worker = WorkerLote(
            self._processing_service,
            arquivos,
            config,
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

        elapsed = time.time() - self._inicio_tempo
        self.stats_widget.atualizar(processados=atual - 1, tempo=elapsed)

    def _on_resultado_arquivo(self, resultado):
        self._ultimo_resultado = resultado
        elapsed = time.time() - self._inicio_tempo

        md = 1 if "markdown" in resultado else 0
        anon = 1 if "anon" in resultado else 0
        yaml = 1 if "yaml" in resultado else 0

        nome = (
            Path(self._ultimo_resultado.get("markdown", "")).stem
            if self._ultimo_resultado.get("markdown")
            else "documento"
        )
        tempo_str = (
            f"{elapsed:.1f}s"
            if elapsed < 60
            else f"{int(elapsed // 60)}m {int(elapsed % 60)}s"
        )

        observacoes = []
        if md:
            observacoes.append("Markdown")
        if anon:
            observacoes.append("Anonimizado")
        if yaml:
            observacoes.append("YAML")

        self.results_table.adicionar_resultado(
            nome,
            "✔ Concluído",
            tempo_str,
            ", ".join(observacoes) if observacoes else "Nenhum arquivo gerado",
        )

        self.stats_widget.atualizar(
            processados=1,
            markdowns=md,
            anonimizados=anon,
            yaml=yaml,
            tempo=elapsed,
        )

        stats = resultado.get("anonymization_stats", {})
        if stats:
            self._exibir_stats_anonimizacao(stats)

        self.status_bar.set_status("✔ Processamento concluído", False)
        self.status_bar.set_progress(100, True)
        self._mostrar_botoes_resultado()
        fade_in(self.results_card)

    def _on_resultado_lote(self, resultado):
        elapsed = time.time() - self._inicio_tempo

        processados = resultado.get("processados", 0)
        erros = resultado.get("erros", 0)

        tempo_str = (
            f"{elapsed:.1f}s"
            if elapsed < 60
            else f"{int(elapsed // 60)}m {int(elapsed % 60)}s"
        )

        if erros > 0:
            self.results_table.adicionar_resultado(
                "Lote", f"✔ {processados} OK, ✖ {erros} erros", tempo_str, ""
            )
        else:
            self.results_table.adicionar_resultado(
                "Lote", "✔ Concluído", tempo_str, f"{processados} arquivos processados"
            )

        self.stats_widget.atualizar(processados=processados, tempo=elapsed)

        if erros > 0:
            self.status_bar.set_status(
                f"✔ Concluído: {processados} arquivos, {erros} erros", False
            )
        else:
            self.status_bar.set_status(f"✔ Concluído: {processados} arquivos", False)
        self.status_bar.set_progress(100, True)
        self._mostrar_botoes_resultado()
        fade_in(self.results_card)

    def _on_erro(self, mensagem):
        mensagem_amigavel = self._traduzir_erro(mensagem)
        self.status_bar.set_status(f"✗ {mensagem_amigavel}", True)
        self.status_bar.set_progress(0, False)

    def _traduzir_erro(self, mensagem):
        mapa_erros = {
            "Documento vazio ou sem conteúdo extraído": "Documento sem texto detectável",
            "Documento com pouco texto extraído": "Documento com pouco texto extraído",
            "Documento parece conter apenas imagens": "PDF composto apenas por imagens",
            "FileNotFoundError": "Arquivo não encontrado",
            "PermissionError": "Sem permissão para acessar o arquivo",
            "IsADirectoryError": "O caminho indicado é uma pasta, não um arquivo",
        }
        for chave, valor in mapa_erros.items():
            if chave in mensagem:
                return valor
        return "Erro durante processamento"

    def _on_finalizado(self):
        self.worker = None

    def _exibir_stats_anonimizacao(self, stats: dict):
        categories = stats.get("categories_found", {})
        if not categories:
            return

        partes = []
        regex_map = {
            "CPF": "CPF",
            "CNPJ": "CNPJ",
            "PROCESSO": "Processo",
            "OAB": "OAB",
            "TELEFONE": "Telefone",
            "EMAIL": "Email",
            "RG": "RG",
            "PLACA": "Placa",
            "NIT": "NIT",
            "PIS": "PIS",
            "CNH": "CNH",
            "IP": "IP",
        }
        spacy_map = {
            "PESSOA": "Pessoas",
            "EMPRESA": "Empresas",
            "LOCAL": "Locais",
        }

        regex_parts = []
        for key, label in regex_map.items():
            if key in categories:
                regex_parts.append(f"{label}: {categories[key]}")

        spacy_parts = []
        for key, label in spacy_map.items():
            if key in categories:
                spacy_parts.append(f"{label}: {categories[key]}")

        if regex_parts:
            partes.append("Regex: " + ", ".join(regex_parts))
        if spacy_parts:
            partes.append("spaCy: " + ", ".join(spacy_parts))

        if partes:
            total = stats.get("total_replacements", 0)
            msg = f"Anonimizados: {total} entidades | " + " | ".join(partes)
            self.status_bar.set_status(msg, False)

    def _mostrar_botoes_resultado(self):
        self.results_table.setVisible(True)
        self.results_card.setVisible(True)
        self.btn_copiar_anon.setVisible(self.chk_anon.isChecked())

    def _ocultar_botoes_resultado(self):
        self.results_table.setVisible(False)
        self.results_card.setVisible(False)

    def copiar_markdown(self):
        if not self._ultimo_resultado:
            self.status_bar.set_status("Nenhum resultado disponível para copiar", True)
            return
        caminho = self._ultimo_resultado.get("markdown")
        if caminho and Path(caminho).exists():
            QGuiApplication.clipboard().setText(
                Path(caminho).read_text(encoding="utf-8")
            )
            self.status_bar.set_status(
                "✔ Markdown copiado para a área de transferência", False
            )
        else:
            self.status_bar.set_status("Arquivo Markdown não disponível", True)

    def copiar_anonimizado(self):
        if not self._ultimo_resultado:
            self.status_bar.set_status("Nenhum resultado disponível para copiar", True)
            return
        caminho = self._ultimo_resultado.get("anon")
        if caminho and Path(caminho).exists():
            QGuiApplication.clipboard().setText(
                Path(caminho).read_text(encoding="utf-8")
            )
            self.status_bar.set_status(
                "✔ Anonimizado copiado para a área de transferência", False
            )
        else:
            self.status_bar.set_status(
                "Arquivo anonimizado não disponível. Verifique se a opção está habilitada.",
                True,
            )

    def _on_arquivos_soltos(self, arquivos):
        if not arquivos:
            return
        eh_pasta = any(Path(a).is_dir() for a in arquivos)
        if eh_pasta:
            self._iniciar_worker_pasta(
                str(next(Path(a) for a in arquivos if Path(a).is_dir()))
            )
        elif len(arquivos) == 1:
            self._iniciar_worker_arquivo(arquivos[0])
        else:
            self._iniciar_worker_lote(arquivos)

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.quit()
            self.worker.wait()
        event.accept()
