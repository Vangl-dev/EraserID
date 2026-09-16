from PySide6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup,
)
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QPushButton, QWidget,
    QGraphicsOpacityEffect, QProgressBar, QSizePolicy, QHBoxLayout,
    QMessageBox,
)

from ui.design_system.colors import Colors
from ui.design_system.spacing import (
    CARD_RADIUS, CARD_PADDING, BUTTON_HEIGHT, BUTTON_RADIUS,
    BUTTON_PADDING_H, SPACING_M, SPACING_L, SPACING_XL,
)
from ui.design_system.typography import get_font
from app_info import APP_NAME, APP_VERSION, APP_DESCRIPTION, APP_AUTHOR


class CardWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CardWidget")
        self.setStyleSheet(f"""
            #CardWidget {{
                background-color: {Colors.Surface.name()};
                border-radius: {CARD_RADIUS}px;
                border: 1px solid {Colors.SurfaceBorder.name()};
            }}
        """)
        self._card_layout = QVBoxLayout(self)
        self._card_layout.setContentsMargins(
            CARD_PADDING, CARD_PADDING, CARD_PADDING, CARD_PADDING
        )
        self._card_layout.setSpacing(SPACING_M)

    @property
    def card_layout(self):
        return self._card_layout


class PrimaryButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(BUTTON_HEIGHT)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.Primary.name()};
                color: white;
                border: none;
                border-radius: {BUTTON_RADIUS}px;
                padding: 0 {BUTTON_PADDING_H}px;
                font-weight: bold;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: {Colors.PrimaryHover.name()};
            }}
            QPushButton:pressed {{
                background-color: {Colors.PrimaryHover.name()};
            }}
            QPushButton:disabled {{
                background-color: {Colors.TextMuted.name()};
                color: {Colors.Surface.name()};
            }}
        """)


class SecondaryButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(BUTTON_HEIGHT)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TextPrimary.name()};
                border: 1px solid {Colors.SurfaceBorder.name()};
                border-radius: {BUTTON_RADIUS}px;
                padding: 0 {BUTTON_PADDING_H}px;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: {Colors.SurfaceHover.name()};
                border-color: {Colors.PrimaryBorder.name()};
            }}
            QPushButton:disabled {{
                color: {Colors.TextMuted.name()};
            }}
        """)


class StatusBarWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StatusBarWidget")
        self.setFixedHeight(36)
        self.setStyleSheet(f"""
            #StatusBarWidget {{
                background-color: {Colors.Surface.name()};
                border-top: 1px solid {Colors.SurfaceBorder.name()};
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(16)

        self.status_label = QLabel("Pronto")
        self.status_label.setFont(get_font(9))
        self.status_label.setStyleSheet(
            f"color: {Colors.TextSecondary.name()}; border: none;"
        )

        self.info_label = QLabel(f"v{APP_VERSION}")
        self.info_label.setFont(get_font(9))
        self.info_label.setStyleSheet(
            f"color: {Colors.TextMuted.name()}; border: none;"
        )

        layout.addWidget(self.status_label, 1, Qt.AlignLeft)
        layout.addWidget(self.info_label, 0, Qt.AlignRight)

    def set_status(self, text, is_error=False):
        color = Colors.Error.name() if is_error else Colors.TextSecondary.name()
        self.status_label.setStyleSheet(f"color: {color}; border: none;")
        self.status_label.setText(text)


class ProcessingCard(CardWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self._file_label = QLabel()
        self._file_label.setFont(get_font(12, bold=True))
        self._file_label.setStyleSheet(f"color: {Colors.TextPrimary.name()}; border: none;")
        self.card_layout.addWidget(self._file_label)

        self._stage_label = QLabel()
        self._stage_label.setFont(get_font(10))
        self._stage_label.setStyleSheet(f"color: {Colors.TextSecondary.name()}; border: none;")
        self.card_layout.addWidget(self._stage_label)

        self.card_layout.addSpacing(SPACING_M)

        self._chunk_bar = QProgressBar()
        self._chunk_bar.setRange(0, 100)
        self._chunk_bar.setValue(0)
        self._chunk_bar.setTextVisible(False)
        self._chunk_bar.setFixedHeight(6)
        self._chunk_bar.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                background-color: {Colors.Background.name()};
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background-color: {Colors.Primary.name()};
                border-radius: 3px;
            }}
        """)
        self.card_layout.addWidget(self._chunk_bar)

        self._chunk_label = QLabel()
        self._chunk_label.setFont(get_font(9))
        self._chunk_label.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none;")
        self.card_layout.addWidget(self._chunk_label)

        self.card_layout.addSpacing(SPACING_L)

        self._overall_bar = QProgressBar()
        self._overall_bar.setRange(0, 100)
        self._overall_bar.setValue(0)
        self._overall_bar.setTextVisible(False)
        self._overall_bar.setFixedHeight(8)
        self._overall_bar.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                background-color: {Colors.Background.name()};
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {Colors.Success.name()};
                border-radius: 4px;
            }}
        """)
        self.card_layout.addWidget(self._overall_bar)

        self._overall_label = QLabel()
        self._overall_label.setFont(get_font(9))
        self._overall_label.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none;")
        self.card_layout.addWidget(self._overall_label)

        self.card_layout.addSpacing(SPACING_M)

        self._time_label = QLabel()
        self._time_label.setFont(get_font(9))
        self._time_label.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none;")
        self.card_layout.addWidget(self._time_label)

    def set_file(self, name):
        self._file_label.setText(name)

    def set_stage(self, text):
        self._stage_label.setText(text)

    def set_chunk(self, current, total, page_range):
        if total <= 1:
            self._chunk_bar.setVisible(False)
            self._chunk_label.setVisible(False)
            return
        self._chunk_bar.setVisible(True)
        self._chunk_label.setVisible(True)
        pct = int((current / total) * 100)
        self._chunk_bar.setValue(pct)
        self._chunk_label.setText(f"Faixa {current}/{total} — páginas {page_range}")

    def set_overall(self, pages_done, pages_total):
        if pages_total > 0:
            pct = int((pages_done / pages_total) * 100)
            self._overall_bar.setValue(pct)
            self._overall_label.setText(
                f"{pages_done} de {pages_total} páginas"
            )

    def set_overall_pct(self, pct):
        self._overall_bar.setValue(min(pct, 100))

    def set_time(self, seconds):
        if seconds < 60:
            text = f"{seconds:.0f}s"
        else:
            m, s = divmod(int(seconds), 60)
            text = f"{m}m {s}s"
        self._time_label.setText(f"Tempo: {text}")

    def reset(self):
        self._file_label.clear()
        self._stage_label.clear()
        self._chunk_bar.setValue(0)
        self._chunk_label.clear()
        self._overall_bar.setValue(0)
        self._overall_label.clear()
        self._time_label.clear()


class CompletionCard(CardWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        success_icon = QLabel("✔")
        success_icon.setFont(get_font(28))
        success_icon.setStyleSheet(f"color: {Colors.Success.name()}; border: none;")
        success_icon.setAlignment(Qt.AlignCenter)
        self.card_layout.addWidget(success_icon)

        self._title = QLabel("Processamento concluído")
        self._title.setFont(get_font(14, bold=True))
        self._title.setAlignment(Qt.AlignCenter)
        self._title.setStyleSheet(f"color: {Colors.TextPrimary.name()}; border: none;")
        self.card_layout.addWidget(self._title)

        self._summary = QLabel()
        self._summary.setFont(get_font(10))
        self._summary.setAlignment(Qt.AlignCenter)
        self._summary.setStyleSheet(f"color: {Colors.TextSecondary.name()}; border: none;")
        self._summary.setWordWrap(True)
        self.card_layout.addWidget(self._summary)

        self.card_layout.addSpacing(SPACING_L)

        self._files_frame = QFrame()
        self._files_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.Background.name()};
                border-radius: {CARD_RADIUS}px;
                border: 1px solid {Colors.SurfaceBorder.name()};
            }}
        """)
        self._files_layout = QVBoxLayout(self._files_frame)
        self._files_layout.setContentsMargins(16, 12, 16, 12)
        self._files_layout.setSpacing(6)
        self.card_layout.addWidget(self._files_frame)

    def set_summary(self, time_str, pages, anon_count):
        parts = [time_str]
        if pages is not None and pages > 0:
            parts.append(f"{pages} páginas")
        if anon_count > 0:
            parts.append(f"{anon_count} dados anonimizados")
        self._summary.setText(" · ".join(parts))

    def add_file(self, name, size_str, icon_text="📄"):
        row = QHBoxLayout()
        row.setSpacing(8)

        icon = QLabel(icon_text)
        icon.setFont(get_font(11))
        icon.setStyleSheet("border: none;")
        icon.setFixedWidth(20)
        row.addWidget(icon)

        lbl = QLabel(name)
        lbl.setFont(get_font(10))
        lbl.setStyleSheet(f"color: {Colors.TextPrimary.name()}; border: none;")
        row.addWidget(lbl, 1)

        size = QLabel(size_str)
        size.setFont(get_font(9))
        size.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none;")
        row.addWidget(size)

        self._files_layout.addLayout(row)

    def clear_files(self):
        while self._files_layout.count():
            item = self._files_layout.takeAt(0)
            if item.layout():
                while item.layout().count():
                    child = item.layout().takeAt(0)
                    if child.widget():
                        child.widget().deleteLater()


class ErrorCard(CardWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        error_icon = QLabel("✖")
        error_icon.setFont(get_font(28))
        error_icon.setStyleSheet(f"color: {Colors.Error.name()}; border: none;")
        error_icon.setAlignment(Qt.AlignCenter)
        self.card_layout.addWidget(error_icon)

        self._title = QLabel("Erro durante o processamento")
        self._title.setFont(get_font(14, bold=True))
        self._title.setAlignment(Qt.AlignCenter)
        self._title.setStyleSheet(f"color: {Colors.TextPrimary.name()}; border: none;")
        self.card_layout.addWidget(self._title)

        self._message = QLabel()
        self._message.setFont(get_font(10))
        self._message.setAlignment(Qt.AlignCenter)
        self._message.setStyleSheet(f"color: {Colors.TextSecondary.name()}; border: none;")
        self._message.setWordWrap(True)
        self.card_layout.addWidget(self._message)

        self.card_layout.addSpacing(SPACING_M)

    def set_message(self, text):
        self._message.setText(text)

    def clear(self):
        self._message.clear()


class FilePreviewCard(CardWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self._file_name = QLabel()
        self._file_name.setFont(get_font(12, bold=True))
        self._file_name.setStyleSheet(f"color: {Colors.TextPrimary.name()}; border: none;")
        self.card_layout.addWidget(self._file_name)

        self._file_info = QLabel()
        self._file_info.setFont(get_font(10))
        self._file_info.setStyleSheet(f"color: {Colors.TextSecondary.name()}; border: none;")
        self.card_layout.addWidget(self._file_info)

        self.card_layout.addSpacing(SPACING_M)

        output_row = QHBoxLayout()
        output_row.setSpacing(8)

        out_label = QLabel("Saída:")
        out_label.setFont(get_font(10))
        out_label.setStyleSheet(f"color: {Colors.TextMuted.name()}; border: none;")
        output_row.addWidget(out_label)

        self._output_path = QLabel()
        self._output_path.setFont(get_font(10))
        self._output_path.setStyleSheet(f"color: {Colors.TextSecondary.name()}; border: none;")
        output_row.addWidget(self._output_path, 1)

        self._change_btn = SecondaryButton("Alterar")
        self._change_btn.setFixedHeight(28)
        self._change_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TextSecondary.name()};
                border: 1px solid {Colors.SurfaceBorder.name()};
                border-radius: 4px;
                padding: 0 10px;
                font-size: 9px;
            }}
            QPushButton:hover {{
                background-color: {Colors.SurfaceHover.name()};
                border-color: {Colors.PrimaryBorder.name()};
            }}
        """)
        output_row.addWidget(self._change_btn)

        self.card_layout.addLayout(output_row)

    def set_file(self, name, size_str, pages_str=None):
        self._file_name.setText(name)
        info_parts = [size_str]
        if pages_str:
            info_parts.append(pages_str)
        self._file_info.setText(" · ".join(info_parts))

    def set_output(self, path):
        self._output_path.setText(path)

    def on_change_output(self, slot):
        self._change_btn.clicked.connect(slot)


class AboutDialog(QMessageBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Sobre {APP_NAME}")
        self.setText(
            f"<h3>{APP_NAME}</h3>"
            f"<p>{APP_DESCRIPTION}</p>"
            f"<p>Versão {APP_VERSION}</p>"
            f"<p>Autor: {APP_AUTHOR}</p>"
            f"<p><small>Licença MIT</small></p>"
        )
        self.setIcon(QMessageBox.Information)
        self.setStyleSheet(f"""
            QMessageBox {{
                background-color: {Colors.Background.name()};
                color: {Colors.TextPrimary.name()};
            }}
            QLabel {{
                color: {Colors.TextPrimary.name()};
                min-width: 350px;
            }}
            QPushButton {{
                background-color: {Colors.Primary.name()};
                color: white;
                border: none;
                border-radius: {BUTTON_RADIUS}px;
                padding: 6px 24px;
                min-width: 60px;
            }}
            QPushButton:hover {{
                background-color: {Colors.PrimaryHover.name()};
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
