import os
import sys
import subprocess
import time
from enum import Enum, auto
from pathlib import Path

from PySide6.QtCore import Qt, QSettings, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QKeySequence, QGuiApplication, QShortcut, QPixmap
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFileDialog, QCheckBox, QStackedWidget, QSizePolicy,
)

from resources import resource_path
from ui.widgets.components import (
    CardWidget, PrimaryButton, SecondaryButton, StatusBarWidget,
    AboutDialog, fade_in, ProcessingCard, CompletionCard,
    ErrorCard, FilePreviewCard,
)
from ui.widgets.drop_area import DropArea
from ui.design_system.typography import get_font
from ui.design_system.spacing import (
    MARGIN_XL, MARGIN_XXL, SPACING_L, SPACING_XL,
)
from ui.design_system.colors import Colors
from src.services.processing_service import ProcessingService


class AppState(Enum):
    INITIAL = auto()
    FILE_SELECTED = auto()
    PROCESSING = auto()
    COMPLETED = auto()
    ERROR = auto()


class MainWindow(QWidget):
    def __init__(self, processing_service: ProcessingService):
        super().__init__()
        self._service = processing_service
        self._settings = QSettings("VanglDev", "EraserID")
        self.setWindowTitle("EraserID")
        self.setMinimumSize(700, 520)
        self.resize(860, 620)

        self._state = AppState.INITIAL
        self._worker = None
        self._result = None
        self._start_time = 0.0
        self._current_file = None
        self._output_dir = None
        self._chunk_current = 0
        self._chunk_total = 0

        self._build_ui()
        self._restore_settings()
        self._connect_signals()
        self._apply_state()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._build_header(root)
        self._build_content(root)
        self._build_status_bar(root)

    def _build_header(self, root):
        header = QWidget()
        header.setFixedHeight(56)
        header.setStyleSheet(f"""
            QWidget {{
                background-color: {Colors.Surface.name()};
                border-bottom: 1px solid {Colors.SurfaceBorder.name()};
            }}
        """)
        hlayout = QHBoxLayout(header)
        hlayout.setContentsMargins(MARGIN_XXL, 0, MARGIN_XXL, 0)

        icon_lbl = QLabel()
        pix = QPixmap(resource_path("icon.png")).scaled(
            22, 22, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        icon_lbl.setPixmap(pix)
        hlayout.addWidget(icon_lbl)

        title = QLabel("EraserID")
        title.setFont(get_font(13, bold=True))
        title.setStyleSheet(f"color: {Colors.TextPrimary.name()};")
        hlayout.addWidget(title)

        hlayout.addStretch()

        about_btn = SecondaryButton("Sobre")
        about_btn.setFixedSize(72, 28)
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
        about_btn.clicked.connect(self._show_about)

        restore_btn = SecondaryButton("Restaurar resposta da IA")
        restore_btn.setFixedHeight(28)
        restore_btn.setToolTip("Trocar os placeholders da resposta da IA pelos dados reais (usa o _mapa.yml)")
        restore_btn.clicked.connect(self._show_restore)
        hlayout.addWidget(restore_btn)
        hlayout.addWidget(about_btn)

        root.addWidget(header)

    def _build_content(self, root):
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(MARGIN_XXL, MARGIN_XL, MARGIN_XXL, MARGIN_XL)
        content_layout.setSpacing(0)

        self._stack = QStackedWidget()
        content_layout.addWidget(self._stack, 1)

        self._build_initial_page()
        self._build_file_selected_page()
        self._build_processing_page()
        self._build_completed_page()
        self._build_error_page()

        root.addWidget(content, 1)

    def _build_status_bar(self, root):
        self.status_bar = StatusBarWidget()
        root.addWidget(self.status_bar)

    def _build_initial_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._drop_area = DropArea()
        layout.addWidget(self._drop_area)

        opts = self._build_options()
        layout.addWidget(opts)

        self._stack.addWidget(page)

    def _build_file_selected_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(SPACING_XL)

        layout.addStretch()

        self._file_preview = FilePreviewCard()
        self._file_preview.on_change_output(self._change_output)
        layout.addWidget(self._file_preview)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(SPACING_L)
        btn_row.addStretch()

        self._start_btn = PrimaryButton("Iniciar Processamento")
        self._start_btn.setMinimumWidth(200)
        btn_row.addWidget(self._start_btn)

        self._cancel_select_btn = SecondaryButton("Cancelar")
        btn_row.addWidget(self._cancel_select_btn)

        layout.addLayout(btn_row)

        layout.addStretch()

        opts = self._build_options()
        layout.addWidget(opts)

        self._stack.addWidget(page)

    def _build_processing_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addStretch()

        self._processing_card = ProcessingCard()
        layout.addWidget(self._processing_card)

        layout.addSpacing(SPACING_XL)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self._cancel_btn = SecondaryButton("Cancelar")
        btn_row.addWidget(self._cancel_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        layout.addStretch()

        self._stack.addWidget(page)

    def _build_completed_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addStretch()

        self._completion_card = CompletionCard()
        layout.addWidget(self._completion_card)

        layout.addSpacing(SPACING_XL)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(SPACING_L)
        btn_row.addStretch()

        self._open_md_btn = SecondaryButton("Abrir Markdown")
        btn_row.addWidget(self._open_md_btn)

        self._open_anon_btn = SecondaryButton("Abrir Anonimizado")
        btn_row.addWidget(self._open_anon_btn)

        self._open_folder_btn = PrimaryButton("Abrir Pasta")
        btn_row.addWidget(self._open_folder_btn)

        layout.addLayout(btn_row)

        layout.addSpacing(SPACING_L)

        retry_row = QHBoxLayout()
        retry_row.addStretch()
        self._new_doc_btn = SecondaryButton("Processar Outro Documento")
        retry_row.addWidget(self._new_doc_btn)
        retry_row.addStretch()
        layout.addLayout(retry_row)

        layout.addStretch()

        self._stack.addWidget(page)

    def _build_error_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addStretch()

        self._error_card = ErrorCard()
        layout.addWidget(self._error_card)

        layout.addSpacing(SPACING_XL)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(SPACING_L)
        btn_row.addStretch()

        self._retry_btn = PrimaryButton("Tentar Novamente")
        btn_row.addWidget(self._retry_btn)

        self._back_btn = SecondaryButton("Voltar")
        btn_row.addWidget(self._back_btn)

        layout.addLayout(btn_row)

        layout.addStretch()

        self._stack.addWidget(page)

    def _build_options(self):
        card = CardWidget()
        layout = card.card_layout

        header_row = QHBoxLayout()
        header_row.setSpacing(8)

        toggle = QLabel("▸")
        toggle.setFont(get_font(10))
        toggle.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none;")
        header_row.addWidget(toggle)

        lbl = QLabel("Opções de exportação")
        lbl.setFont(get_font(10, bold=True))
        lbl.setStyleSheet(f"color: {Colors.TextSecondary.name()}; border: none;")
        header_row.addWidget(lbl)
        header_row.addStretch()

        layout.addLayout(header_row)

        self._options_body = QWidget()
        body_layout = QVBoxLayout(self._options_body)
        body_layout.setContentsMargins(20, 0, 0, 0)
        body_layout.setSpacing(6)

        self._chk_md = QCheckBox("Markdown original")
        self._chk_md.setChecked(True)
        self._chk_anon = QCheckBox("Markdown anonimizado")
        self._chk_anon.setChecked(True)
        self._chk_yaml = QCheckBox("YAML")
        self._chk_yaml.setChecked(False)
        self._chk_diag = QCheckBox("Diagnósticos")
        self._chk_diag.setChecked(False)
        self._chk_mineru_docs = QCheckBox("Usar o MinerU também para DOCX/ODT (tarjado e revisado)")
        self._chk_mineru_docs.setChecked(False)
        self._chk_mineru_docs.setToolTip(
            "Desmarcado: DOCX, ODT e DOC são convertidos no computador, sem envio. "
            "Marcado: são tarjados, revisados e enviados ao MinerU, como o PDF.")
        # Não é salvo nas preferências: volta desmarcado a cada abertura (DECISION-020).
        self._chk_convert_only = QCheckBox("Só converter: PDF sem dados pessoais, enviado sem tarja")
        self._chk_convert_only.setChecked(False)
        self._chk_convert_only.setToolTip(
            "Para livros, manuais e legislação. Gera só o Markdown, sem anonimização. "
            "Nunca use em documentos de clientes.")

        for chk in [self._chk_md, self._chk_anon, self._chk_yaml, self._chk_diag,
                    self._chk_mineru_docs, self._chk_convert_only]:
            chk.setFont(get_font(10))
            chk.setStyleSheet(f"color: {Colors.TextSecondary.name()};")
            body_layout.addWidget(chk)

        layout.addWidget(self._options_body)
        self._options_body.setVisible(False)

        self._toggle_options = toggle
        self._options_visible = False
        self._toggle_card = card
        return card

    def _toggle_options_panel(self):
        self._options_visible = not self._options_visible
        self._options_body.setVisible(self._options_visible)
        self._toggle_options.setText("▾" if self._options_visible else "▸")

    def _connect_signals(self):
        self._toggle_card.mousePressEvent = lambda e: self._toggle_options_panel()

        self._drop_area.arquivos_soltos.connect(self._on_files_dropped)
        self._start_btn.clicked.connect(self._start_processing)
        self._cancel_select_btn.clicked.connect(self._go_initial)
        self._cancel_btn.clicked.connect(self._cancel_processing)
        self._open_md_btn.clicked.connect(self._open_markdown)
        self._open_anon_btn.clicked.connect(self._open_anonymized)
        self._open_folder_btn.clicked.connect(self._open_output_folder)
        self._new_doc_btn.clicked.connect(self._go_initial)
        self._retry_btn.clicked.connect(self._retry_processing)
        self._back_btn.clicked.connect(self._go_initial)

        self._chk_md.stateChanged.connect(self._save_settings)
        self._chk_anon.stateChanged.connect(self._save_settings)
        self._chk_yaml.stateChanged.connect(self._save_settings)
        self._chk_diag.stateChanged.connect(self._save_settings)
        self._chk_mineru_docs.stateChanged.connect(self._save_settings)

        shortcut_open = QShortcut(QKeySequence.StandardKey.Open, self)
        shortcut_open.activated.connect(self._select_file)

    def _apply_state(self):
        states = {
            AppState.INITIAL: 0,
            AppState.FILE_SELECTED: 1,
            AppState.PROCESSING: 2,
            AppState.COMPLETED: 3,
            AppState.ERROR: 4,
        }
        self._stack.setCurrentIndex(states[self._state])

        if self._state == AppState.INITIAL:
            self.status_bar.set_status("Pronto")
        elif self._state == AppState.FILE_SELECTED:
            name = self._current_file.name if self._current_file else ""
            self.status_bar.set_status(f"Arquivo: {name}")
        elif self._state == AppState.PROCESSING:
            pass
        elif self._state == AppState.COMPLETED:
            self.status_bar.set_status("✔ Processamento concluído")
        elif self._state == AppState.ERROR:
            self.status_bar.set_status("Erro durante processamento", True)

    def _set_state(self, new_state):
        self._state = new_state
        self._apply_state()

    def _on_files_dropped(self, paths):
        if not paths:
            return
        if len(paths) == 1:
            self._select_single_file(Path(paths[0]))
        else:
            self._select_single_file(Path(paths[0]))

    def _select_file(self):
        if self._state == AppState.PROCESSING:
            return
        files, _ = QFileDialog.getOpenFileNames(
            self, "Selecionar documentos", "",
            "Documentos (*.pdf *.docx *.odt *.doc *.dotx *.rtf *.txt *.html *.htm);;Todos (*)"
        )
        if files:
            self._select_single_file(Path(files[0]))

    def _select_single_file(self, path):
        if not path.is_file():
            return
        self._current_file = path
        self._output_dir = None

        size_kb = path.stat().st_size / 1024
        size_str = f"{size_kb:.0f} KB" if size_kb < 1024 else f"{size_kb/1024:.1f} MB"

        pages_str = None
        if path.suffix.lower() == ".pdf":
            try:
                import subprocess
                info = subprocess.run(
                    ["pdfinfo", "--", str(path)],
                    capture_output=True, text=True, timeout=5, check=False
                )
                for line in info.stdout.splitlines():
                    if line.startswith("Pages:"):
                        pages_str = f"{line.partition(':')[2].strip()} páginas"
                        break
            except Exception:
                pass

        output = self._get_output_dir()
        self._file_preview.set_file(path.name, size_str, pages_str)
        self._file_preview.set_output(str(output))

        self._set_state(AppState.FILE_SELECTED)

    def _get_output_dir(self):
        if self._output_dir:
            return self._output_dir
        saved = self._settings.value("pasta_saida", "")
        explicit = self._settings.value("pasta_saida_explicita", False, type=bool)
        if explicit and saved:
            return Path(saved)
        return self._current_file.parent if self._current_file else Path.home()

    def _change_output(self):
        current = str(self._get_output_dir())
        folder = QFileDialog.getExistingDirectory(self, "Selecionar pasta de saída", current)
        if folder:
            self._output_dir = Path(folder)
            self._settings.setValue("pasta_saida", folder)
            self._settings.setValue("pasta_saida_explicita", True)
            self._file_preview.set_output(folder)

    def _start_processing(self):
        if not self._current_file:
            return

        if not self._current_file.is_file():
            self._error_card.set_message("Arquivo não encontrado.")
            self._set_state(AppState.ERROR)
            self.status_bar.set_status("✗ Arquivo não encontrado", True)
            return

        convert_only = (self._chk_convert_only.isChecked()
                        and self._current_file.suffix.lower() == ".pdf")
        if convert_only:
            from ui.progress_window import confirm_convert_only

            if not confirm_convert_only(self):
                return

        self._chunk_current = 0
        self._chunk_total = 0
        self._set_state(AppState.PROCESSING)
        self._processing_card.reset()
        self._processing_card.set_file(self._current_file.name)
        self._processing_card.set_stage("Convertendo...")

        self._start_time = time.time()

        config = {
            "workflow": "conversion",
            "conversion_engine": "mineru",
            "exports": {
                "markdown": self._chk_md.isChecked(),
                "anonymized": self._chk_anon.isChecked(),
                "yaml": self._chk_yaml.isChecked(),
            },
            "diagnostics": self._chk_diag.isChecked(),
            "mineru_documents": self._chk_mineru_docs.isChecked(),
            "convert_only": convert_only,
            "output_path": self._get_output_dir(),
        }

        from ui.review_dialog import ReviewBridge
        from ui.workers import WorkerArquivo

        # O MinerU só recebe o PDF depois da revisão aprovada (DECISION-017).
        self._review_bridge = ReviewBridge(self)
        config["review_callback"] = self._review_bridge.callback
        self._worker = WorkerArquivo(
            self._service, str(self._current_file), config
        )
        self._worker.resultado.connect(self._on_result)
        self._worker.progresso.connect(self._on_progress)
        self._worker.erro.connect(self._on_error)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _cleanup_worker(self):
        if self._worker is None:
            return
        if self._worker.isRunning():
            self._worker.quit()
            self._worker.wait(3000)
        try:
            self._worker.resultado.disconnect()
            self._worker.progresso.disconnect()
            self._worker.erro.disconnect()
            self._worker.finished.disconnect()
        except (RuntimeError, TypeError):
            pass
        self._worker = None

    def _cancel_processing(self):
        self._cleanup_worker()
        self._go_initial()

    def _retry_processing(self):
        if self._current_file:
            self._cleanup_worker()
            self._start_processing()

    def _go_initial(self):
        self._current_file = None
        self._result = None
        self._output_dir = None
        self._set_state(AppState.INITIAL)

    def _on_progress(self, stage, data):
        elapsed = time.time() - self._start_time
        self._processing_card.set_time(elapsed)

        stage_map = {
            "redacting": "Protegendo dados pessoais...",
            "review": "Aguardando sua revisão...",
            "converting": "Convertendo com MinerU...",
            "uploading": "Enviando documento...",
            "processing": "Processando páginas...",
            "downloading": "Baixando resultado...",
            "normalization": "Normalizando...",
            "anonymization": "Anonimizando...",
            "validation": "Validando...",
        }

        if stage in ("ocr", "ocr_check"):
            verb = "Lendo" if stage == "ocr" else "Conferindo"
            self._processing_card.set_stage(
                f"{verb} página digitalizada {data.get('current', 0)} de {data.get('total', 0)}...")
            return
        if stage == "chunk":
            self._chunk_current = data.get("current", 0)
            self._chunk_total = data.get("total", 0)
            self._processing_card.set_chunk(
                self._chunk_current,
                self._chunk_total,
                data.get("page_range", ""),
            )
            self._processing_card.set_stage(
                f"Faixa {self._chunk_current}/{self._chunk_total}"
            )
            if self._chunk_total > 0:
                pct = int((self._chunk_current / self._chunk_total) * 100)
                self._processing_card.set_overall_pct(pct)
        elif stage in ("normalization", "anonymization", "validation"):
            self._processing_card.set_stage(stage_map.get(stage, "Processando..."))
            self._processing_card.set_overall_pct(100)
        else:
            self._processing_card.set_stage(stage_map.get(stage, "Processando..."))

    def _on_result(self, result):
        self._result = result
        self._set_state(AppState.COMPLETED)

        elapsed = time.time() - self._start_time
        pages = result.get("anonymization_stats", {}).get("total_replacements", 0)

        md_path = result.get("markdown")
        anon_path = result.get("anon")
        validation_path = result.get("validation")

        stats = result.get("anonymization_stats", {})
        total_replacements = stats.get("total_replacements", 0)
        if total_replacements == 0:
            total_replacements = stats.get("total", 0)

        if elapsed < 60:
            time_str = f"{elapsed:.0f}s"
        else:
            m, s = divmod(int(elapsed), 60)
            time_str = f"{m}m {s}s"

        md_pages = 0
        if md_path and Path(md_path).exists():
            content = Path(md_path).read_text(encoding="utf-8")
            md_pages = content.count("<!-- PAGE:")

        if md_pages > 0:
            self._completion_card.set_summary(time_str, md_pages, total_replacements)
        else:
            self._completion_card.set_summary(time_str, None, total_replacements)
        self._completion_card.clear_files()

        if md_path and Path(md_path).exists():
            size = Path(md_path).stat().st_size
            size_str = f"{size/1024:.0f} KB" if size > 1024 else f"{size} B"
            self._completion_card.add_file(
                Path(md_path).name, size_str, "📝"
            )

        if anon_path and Path(anon_path).exists():
            size = Path(anon_path).stat().st_size
            size_str = f"{size/1024:.0f} KB" if size > 1024 else f"{size} B"
            self._completion_card.add_file(
                Path(anon_path).name, size_str, "🔒"
            )

        if validation_path and Path(validation_path).exists():
            size = Path(validation_path).stat().st_size
            size_str = f"{size} B"
            self._completion_card.add_file(
                Path(validation_path).name, size_str, "✓"
            )

        # Botões só ficam ativos com o arquivo gerado (antes falhavam em silêncio).
        has_md = bool(md_path and Path(md_path).exists())
        has_anon = bool(anon_path and Path(anon_path).exists())
        self._open_md_btn.setEnabled(has_md)
        self._open_md_btn.setToolTip("" if has_md else
                                     "Não gerado: marque \"Markdown original\" nas opções de exportação.")
        self._open_anon_btn.setEnabled(has_anon)
        self._open_anon_btn.setToolTip("" if has_anon else
                                       "Não gerado: marque \"Markdown anonimizado\" nas opções de exportação.")

        self.status_bar.set_status("✔ Processamento concluído" if has_anon else
                                   "✔ Concluído, sem o Markdown anonimizado (opção desmarcada)")
        fade_in(self._completion_card)

    def _on_error(self, message):
        friendly = self._translate_error(message)
        self._error_card.set_message(friendly)
        self._set_state(AppState.ERROR)
        self.status_bar.set_status(f"✗ {friendly}", True)

    def _on_finished(self):
        QTimer.singleShot(100, self._deferred_cleanup)

    def _deferred_cleanup(self):
        if self._worker:
            if self._worker.isRunning():
                self._worker.wait(3000)
            self._worker = None

    def _translate_error(self, msg):
        if msg.startswith(("Proteção de dados:", "Formato não suportado:", "Falha na conversão local:")):
            # Bloqueio da tarja: a mensagem já é explicativa e não contém dados pessoais.
            return msg
        mappings = {
            "Documento vazio ou sem conteúdo extraído": "Documento sem texto detectável",
            "Documento com pouco texto extraído": "Documento com pouco texto extraído",
            "Documento parece conter apenas imagens": "PDF composto apenas por imagens",
            "FileNotFoundError": "Arquivo não encontrado",
            "PermissionError": "Sem permissão para acessar o arquivo",
            "MinerU não conseguiu processar": "A API MinerU não conseguiu processar o documento",
            "Chave de API inválida": "Chave de API MinerU inválida ou expirada",
            "Limite de requisições": "Limite de requisições da API MinerU excedido",
            "Tempo máximo de espera": "A API MinerU demorou demais para responder",
            "Falha ao enviar": "Falha ao enviar documento ao MinerU",
            "Falha ao baixar": "Falha ao baixar resultado do MinerU",
        }
        for key, value in mappings.items():
            if key in msg:
                return value
        return "Erro durante o processamento"

    def _open_markdown(self):
        if self._result and self._result.get("markdown"):
            self._open_file(self._result["markdown"])

    def _open_anonymized(self):
        if self._result and self._result.get("anon"):
            self._open_file(self._result["anon"])

    def _open_output_folder(self):
        path = None
        if self._result:
            path = self._result.get("output_dir")
        if not path:
            path = str(self._get_output_dir())
        self._open_path(path)

    def _open_file(self, filepath):
        if not filepath or not Path(filepath).exists():
            self.status_bar.set_status("✗ Arquivo não encontrado para abrir", True)
            return
        self._open_path(filepath)

    def _open_path(self, path):
        """Abre pelo Qt: no Wayland, ele traz a janela para a frente (o xdg-open direto
        podia abrir o Dolphin atrás das outras janelas)."""
        if QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            return
        try:
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except OSError:
            self.status_bar.set_status(f"✗ Não foi possível abrir: {Path(path).name}", True)

    def _show_about(self):
        AboutDialog(self).exec()

    def _show_restore(self):
        from ui.restore_dialog import RestoreDialog

        RestoreDialog(self, start_dir=self._get_output_dir()).exec()

    def _restore_settings(self):
        self._chk_md.setChecked(self._settings.value("gerar_md", True, type=bool))
        self._chk_anon.setChecked(self._settings.value("gerar_anon", True, type=bool))
        self._chk_yaml.setChecked(self._settings.value("gerar_yaml", False, type=bool))
        self._chk_diag.setChecked(self._settings.value("gerar_diagnostics", False, type=bool))
        self._chk_mineru_docs.setChecked(self._settings.value("mineru_documentos", False, type=bool))

    def _save_settings(self):
        self._settings.setValue("gerar_md", self._chk_md.isChecked())
        self._settings.setValue("gerar_anon", self._chk_anon.isChecked())
        self._settings.setValue("gerar_yaml", self._chk_yaml.isChecked())
        self._settings.setValue("gerar_diagnostics", self._chk_diag.isChecked())
        self._settings.setValue("mineru_documentos", self._chk_mineru_docs.isChecked())

    def closeEvent(self, event):
        if self._worker and self._worker.isRunning():
            self._worker.quit()
            self._worker.wait(3000)
        event.accept()
