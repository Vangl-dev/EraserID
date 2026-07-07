from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QSizePolicy,
)

from resources import resource_path
from ui.design_system.typography import get_font
from ui.design_system.spacing import CARD_RADIUS, SPACING_XL
from ui.design_system.colors import Colors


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

        instr_sub = QLabel(
            "Arraste e solte arquivos aqui\nou utilize os botões abaixo."
        )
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
