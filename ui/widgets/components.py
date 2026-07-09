from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QGraphicsOpacityEffect, QMessageBox, QTextEdit, QProgressBar,
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon

from ui.design_system.spacing import (
    CARD_RADIUS, CARD_PADDING, BUTTON_HEIGHT, BUTTON_RADIUS, SPACING_M,
)
from ui.design_system.typography import get_font
from ui.design_system.colors import Colors


class CardWidget(QFrame):
    def __init__(self, title=None, parent=None):
        super().__init__(parent)
        self.setObjectName("CardWidget")
        self.setStyleSheet(f"""
            #CardWidget {{
                background-color: {Colors.Surface.name()};
                border-radius: {CARD_RADIUS}px;
                border: 1px solid {Colors.SurfaceBorder.name()};
            }}
        """)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(
            CARD_PADDING, CARD_PADDING, CARD_PADDING, CARD_PADDING
        )
        self.layout.setSpacing(SPACING_M)

        if title:
            self.add_title(title)

    def add_title(self, text):
        lbl = QLabel(text)
        lbl.setFont(get_font(11, bold=True))
        lbl.setStyleSheet(
            f"color: {Colors.TextSecondary.name()}; border: none;"
        )
        self.layout.addWidget(lbl)


class PrimaryButton(QPushButton):
    def __init__(self, text, icon_name=None, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(BUTTON_HEIGHT)
        self.setCursor(Qt.PointingHandCursor)

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.Primary.name()};
                color: white;
                border: 1px solid {Colors.PrimaryBorder.name()};
                border-radius: {BUTTON_RADIUS}px;
                padding: 0 16px;
                font-weight: bold;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: {Colors.PrimaryHover.name()};
            }}
            QPushButton:pressed {{
                background-color: #2980b9;
            }}
        """)

        if icon_name:
            icon = QIcon.fromTheme(icon_name)
            if not icon.isNull():
                self.setIcon(icon)


class SecondaryButton(QPushButton):
    def __init__(self, text, icon_name=None, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(BUTTON_HEIGHT)
        self.setCursor(Qt.PointingHandCursor)

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TextPrimary.name()};
                border: 1px solid {Colors.SurfaceBorder.name()};
                border-radius: {BUTTON_RADIUS}px;
                padding: 0 16px;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: {Colors.SurfaceHover.name()};
                border-color: {Colors.PrimaryBorder.name()};
            }}
        """)

        if icon_name:
            icon = QIcon.fromTheme(icon_name)
            if not icon.isNull():
                self.setIcon(icon)


class StatusBarWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StatusBarWidget")
        self.setFixedHeight(28)
        self.setStyleSheet(f"""
            #StatusBarWidget {{
                background-color: {Colors.Surface.name()};
                border-top: 1px solid {Colors.SurfaceBorder.name()};
            }}
            QLabel {{ border: none; }}
            QProgressBar {{
                border: none;
                background-color: {Colors.Background.name()};
                border-radius: 2px;
                max-height: 4px;
                min-height: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {Colors.Primary.name()};
                border-radius: 2px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(16)

        self.status_label = QLabel("✔ Pronto")
        self.status_label.setFont(get_font(9))
        self.status_label.setStyleSheet(
            f"color: {Colors.TextSecondary.name()}; border: none;"
        )

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedWidth(150)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)

        import sys
        from app_info import APP_VERSION

        self.info_label = QLabel(
            f"v{APP_VERSION} | Qt 6 | Python {sys.version.split()[0]}"
        )
        self.info_label.setAlignment(Qt.AlignRight)
        self.info_label.setFont(get_font(9))
        self.info_label.setStyleSheet(
            f"color: {Colors.TextMuted.name()}; border: none;"
        )

        layout.addWidget(self.status_label, 1, Qt.AlignLeft)
        layout.addWidget(self.progress_bar, 0, Qt.AlignCenter)
        layout.addWidget(self.info_label, 1, Qt.AlignRight)

    def set_status(self, text, is_error=False):
        color = Colors.Error.name() if is_error else Colors.TextSecondary.name()
        self.status_label.setStyleSheet(f"color: {color}; border: none;")
        self.status_label.setText(text)

    def set_progress(self, value, visible=True):
        self.progress_bar.setValue(value)
        self.progress_bar.setVisible(visible)


class StatsWidget(CardWidget):
    def __init__(self):
        super().__init__(title="Estatísticas")
        self.stats = {}
        labels = [
            ("processados", "Arquivos processados"),
            ("markdowns", "Markdowns"),
            ("anonimizados", "Anonimizados"),
            ("yaml", "YAML"),
            ("tempo", "Tempo"),
        ]

        from PySide6.QtWidgets import QGridLayout

        grid = QGridLayout()
        grid.setSpacing(12)

        for i, (key, text) in enumerate(labels):
            lbl = QLabel(text)
            lbl.setStyleSheet(
                f"color: {Colors.TextSecondary.name()}; border: none;"
            )
            val = QLabel("0")
            val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            val.setFont(get_font(10, bold=True))
            val.setStyleSheet(
                f"color: {Colors.TextPrimary.name()}; border: none;"
            )
            grid.addWidget(lbl, i, 0)
            grid.addWidget(val, i, 1)
            self.stats[key] = val

        self.layout.addLayout(grid)

    def atualizar(
        self, processados=0, markdowns=0, anonimizados=0, yaml=0, tempo=0.0
    ):
        self.stats["processados"].setText(str(processados))
        self.stats["markdowns"].setText(str(markdowns))
        self.stats["anonimizados"].setText(str(anonimizados))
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


class QueueWidget(CardWidget):
    def __init__(self):
        super().__init__(title="Fila de Processamento")
        self.lista = QVBoxLayout()
        self.lista.setSpacing(8)
        self.layout.addLayout(self.lista)

        self.placeholder = QLabel("Nenhum arquivo na fila")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet(
            f"color: {Colors.TextMuted.name()}; border: none; padding: 16px;"
        )
        self.lista.addWidget(self.placeholder)
        self.items = []

    def adicionar(self, nome):
        if self.placeholder.isVisible():
            self.placeholder.setVisible(False)

        item = QLabel(f"  {nome}")
        item.setStyleSheet("border: none;")
        item.setFont(get_font(10))
        self.lista.addWidget(item)
        self.items.append({"nome": nome, "label": item})
        return len(self.items) - 1

    def processando(self, idx):
        if idx < len(self.items):
            self.items[idx]["label"].setText(
                f"  ⏳ {self.items[idx]['nome']}"
            )
            self.items[idx]["label"].setStyleSheet(
                f"color: {Colors.TextPrimary.name()}; border: none;"
            )

    def concluir(self, idx):
        if idx < len(self.items):
            self.items[idx]["label"].setText(
                f"  ✔ {self.items[idx]['nome']}"
            )
            self.items[idx]["label"].setStyleSheet(
                f"color: {Colors.Success.name()}; border: none;"
            )

    def erro(self, idx):
        if idx < len(self.items):
            self.items[idx]["label"].setText(
                f"  ✗ {self.items[idx]['nome']}"
            )
            self.items[idx]["label"].setStyleSheet(
                f"color: {Colors.Error.name()}; border: none;"
            )

    def limpar(self):
        for item in self.items:
            item["label"].setVisible(False)
        self.items.clear()
        self.placeholder.setVisible(True)


class DetailsWidget(CardWidget):
    def __init__(self):
        super().__init__(title="Detalhes")
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setMaximumHeight(140)
        self.text_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.Background.name()};
                border: 1px solid {Colors.SurfaceBorder.name()};
                border-radius: {CARD_RADIUS}px;
                color: {Colors.TextSecondary.name()};
                padding: 12px;
            }}
        """)
        self.layout.addWidget(self.text_edit)

    def adicionar_log(self, texto):
        self.text_edit.append(texto)

    def limpar(self):
        self.text_edit.clear()


class ResultsTableWidget(CardWidget):
    def __init__(self):
        super().__init__(title="Resultados da Conversão")
        from PySide6.QtWidgets import (
            QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
        )
        from PySide6.QtGui import QColor

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Arquivo", "Status", "Tempo", "Observações"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {Colors.Background.name()};
                border: 1px solid {Colors.SurfaceBorder.name()};
                border-radius: {CARD_RADIUS}px;
                gridline-color: {Colors.SurfaceBorder.name()};
            }}
            QTableWidget::item {{
                padding: 8px;
                border: none;
            }}
            QTableWidget::item:selected {{
                background-color: {Colors.Primary.name()};
                color: white;
            }}
            QHeaderView::section {{
                background-color: {Colors.Surface.name()};
                color: {Colors.TextSecondary.name()};
                border: none;
                border-bottom: 1px solid {Colors.SurfaceBorder.name()};
                padding: 8px;
                font-weight: bold;
            }}
        """)
        self.table.setMaximumHeight(200)
        self.layout.addWidget(self.table)
        self._resultados = []

    def adicionar_resultado(self, nome, status, tempo, observacoes=""):
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QColor

        row = self.table.rowCount()
        self.table.insertRow(row)

        item_nome = QTableWidgetItem(nome)
        item_nome.setForeground(Colors.TextPrimary)
        self.table.setItem(row, 0, item_nome)

        item_status = QTableWidgetItem(status)
        if "✔" in status:
            item_status.setForeground(Colors.Success)
        elif "⚠" in status:
            item_status.setForeground(QColor(234, 179, 8))
        elif "✖" in status:
            item_status.setForeground(Colors.Error)
        self.table.setItem(row, 1, item_status)

        item_tempo = QTableWidgetItem(tempo)
        item_tempo.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(row, 2, item_tempo)

        item_obs = QTableWidgetItem(observacoes)
        item_obs.setForeground(Colors.TextSecondary)
        self.table.setItem(row, 3, item_obs)

        self._resultados.append({
            "nome": nome,
            "status": status,
            "tempo": tempo,
            "observacoes": observacoes,
        })

    def limpar(self):
        self.table.setRowCount(0)
        self._resultados.clear()

    def obter_resultados(self):
        return self._resultados


class AboutDialog(QMessageBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        from app_info import APP_NAME, APP_VERSION, APP_DESCRIPTION, APP_AUTHOR

        self.setWindowTitle(f"Sobre o {APP_NAME}")
        about_text = (
            f"<h2>{APP_NAME}</h2>"
            f"<p>{APP_DESCRIPTION}</p>"
            f"<p><b>v{APP_VERSION}</b></p>"
            f"<p>Desenvolvido por {APP_AUTHOR}</p>"
            f"<p>Desenvolvido com Python + Qt</p>"
            f"<hr>"
            f"<p style='color: {Colors.TextSecondary.name()}; font-size: 10px;'>"
            f"O EraserID utiliza diferentes estratégias de extração de texto. "
            f"Documentos muito diagramados ou digitalizados podem exigir ferramentas especializadas."
            f"</p>"
        )
        self.setText(about_text)
        self.setStandardButtons(QMessageBox.Ok)
        self.setStyleSheet(f"""
            QMessageBox {{
                background-color: {Colors.Background.name()};
                color: {Colors.TextPrimary.name()};
            }}
            QLabel {{
                color: {Colors.TextPrimary.name()};
                min-width: 400px;
            }}
            QPushButton {{
                background-color: {Colors.Primary.name()};
                color: white;
                border-radius: {BUTTON_RADIUS}px;
                padding: 8px 24px;
            }}
        """)


def fade_in(widget, duration=300):
    effect = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(effect)

    anim = QPropertyAnimation(effect, b"opacity")
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.InOutQuad)
    anim.start()

    widget._fade_anim = anim
