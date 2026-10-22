from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDragLeaveEvent, QDropEvent, QPixmap
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QPushButton, QSizePolicy

from ui.design_system.colors import Colors
from ui.design_system.spacing import (
    CARD_RADIUS, CARD_PADDING, DROP_AREA_MIN_HEIGHT,
    SPACING_M, SPACING_L, SPACING_XL,
)
from ui.design_system.typography import get_font
from resources import resource_path


class DropArea(QFrame):
    arquivos_soltos = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setMinimumHeight(DROP_AREA_MIN_HEIGHT)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._drag_hover = False

        self.setStyleSheet(f"""
            QFrame#DropArea {{
                background-color: {Colors.Surface.name()};
                border: 2px dashed {Colors.SurfaceBorder.name()};
                border-radius: {CARD_RADIUS}px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(SPACING_M)

        layout.addStretch()

        icon_label = QLabel()
        icon_pixmap = QPixmap(resource_path("icon256.png"))
        if not icon_pixmap.isNull():
            icon_label.setPixmap(
                icon_pixmap.scaled(72, 72, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("border: none;")
        layout.addWidget(icon_label)

        title = QLabel("Arraste um documento aqui")
        title.setFont(get_font(16, bold=True))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"color: {Colors.TextPrimary.name()}; border: none;")
        layout.addWidget(title)

        subtitle = QLabel("ou")
        subtitle.setFont(get_font(11))
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none;")
        layout.addWidget(subtitle)

        self._select_btn = QPushButton("Selecionar Arquivo")
        self._select_btn.setMinimumHeight(BUTTON_HEIGHT := 40)
        self._select_btn.setCursor(Qt.PointingHandCursor)
        self._select_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.Primary.name()};
                color: white;
                border: none;
                border-radius: {8}px;
                padding: 0 {20}px;
                font-weight: bold;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: {Colors.PrimaryHover.name()};
            }}
        """)
        self._select_btn.clicked.connect(self._open_file_dialog)
        layout.addWidget(self._select_btn, 0, Qt.AlignCenter)

        formats = QLabel("PDF, DOCX, ODT, DOC, RTF, TXT, HTML")
        formats.setFont(get_font(9))
        formats.setAlignment(Qt.AlignCenter)
        formats.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none; padding-top: 8px;")
        layout.addWidget(formats)

        layout.addStretch()

    def _open_file_dialog(self):
        from PySide6.QtWidgets import QFileDialog
        files, _ = QFileDialog.getOpenFileNames(
            self, "Selecionar documentos", "",
            "Documentos (*.pdf *.docx *.odt *.doc *.dotx *.rtf *.txt *.html *.htm);;Todos os arquivos (*)"
        )
        if files:
            self.arquivos_soltos.emit(files)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            self._drag_hover = True
            self.setStyleSheet(f"""
                QFrame#DropArea {{
                    background-color: {Colors.PrimaryLight.name()};
                    border: 2px dashed {Colors.Primary.name()};
                    border-radius: {CARD_RADIUS}px;
                }}
            """)
            event.acceptProposedAction()

    def dragLeaveEvent(self, event: QDragLeaveEvent):
        self._drag_hover = False
        self.setStyleSheet(f"""
            QFrame#DropArea {{
                background-color: {Colors.Surface.name()};
                border: 2px dashed {Colors.SurfaceBorder.name()};
                border-radius: {CARD_RADIUS}px;
            }}
        """)

    def dropEvent(self, event: QDropEvent):
        self._drag_hover = False
        self.setStyleSheet(f"""
            QFrame#DropArea {{
                background-color: {Colors.Surface.name()};
                border: 2px dashed {Colors.SurfaceBorder.name()};
                border-radius: {CARD_RADIUS}px;
            }}
        """)
        paths = []
        for url in event.mimeData().urls():
            if url.isLocalFile():
                paths.append(url.toLocalFile())
        if paths:
            self.arquivos_soltos.emit(paths)
