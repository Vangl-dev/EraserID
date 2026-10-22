"""Tela de revisão antes do envio ao MinerU (etapa 5).

Mostra as páginas exatamente como vão ao MinerU, o que foi tarjado, os
possíveis nomes não confirmados e as páginas com imagem. O usuário pode marcar
nomes e desenhar áreas para tarjar (assinatura, carimbo, foto). Nada é enviado
sem "Aprovar e enviar".
"""

from __future__ import annotations

import fitz
from PySide6.QtCore import QObject, QPoint, QRect, Qt, QThread, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.document_pipeline.review import ManualArea, ReviewDecision, ReviewRequest
from ui.design_system.colors import Colors

PAGE_MAX_HEIGHT = 760
PAGE_MAX_WIDTH = 600


class PageCanvas(QLabel):
    """Página renderizada; no modo de desenho, arrastar o mouse marca uma área."""

    area_drawn = Signal(QRect)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.draw_mode = False
        self.overlays: list[QRect] = []
        self._start: QPoint | None = None
        self._current: QRect | None = None

    def mousePressEvent(self, event):
        if self.draw_mode and event.button() == Qt.LeftButton:
            self._start = event.position().toPoint()
            self._current = QRect(self._start, self._start)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._start is not None:
            self._current = QRect(self._start, event.position().toPoint()).normalized()
            self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._start is not None and self._current is not None:
            rect = self._current.normalized()
            self._start = self._current = None
            if rect.width() > 4 and rect.height() > 4:
                self.area_drawn.emit(rect)
            self.update()
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setPen(QPen(Colors.Error, 2))
        fill = QColor(Colors.Error)
        fill.setAlpha(60)
        for rect in self.overlays + ([self._current] if self._current else []):
            painter.fillRect(rect, fill)
            painter.drawRect(rect)
        painter.end()


class ReviewDialog(QDialog):
    def __init__(self, request: ReviewRequest, parent=None):
        super().__init__(parent)
        self._request = request
        self._doc = fitz.open(request.redacted_pdf) if request.redacted_pdf else None
        self._page = 0
        self._zoom = 1.0
        self._areas: list[ManualArea] = []
        self.setWindowTitle(f"Revisão antes do envio — {request.source.name}")
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint)
        self.setModal(True)
        self.resize(1040, 860)
        self._build()
        self._render()

    # --- montagem ---------------------------------------------------------

    def _build(self) -> None:
        root = QVBoxLayout(self)
        intro = QLabel(
            "Confira as páginas como vão ao MinerU. Marque os nomes que escaparam e "
            "desenhe áreas sobre assinaturas, carimbos ou fotos. Nada é enviado antes de aprovar."
        )
        intro.setWordWrap(True)
        intro.setStyleSheet(f"color: {Colors.TextSecondary.name()};")
        root.addWidget(intro)

        body = QHBoxLayout()
        root.addLayout(body, 1)

        left = QVBoxLayout()
        if self._doc is None:  # DOCX: sem páginas, o texto como vai ao MinerU
            self._preview = QPlainTextEdit(self._request.text_preview)
            self._preview.setReadOnly(True)
            left.addWidget(self._preview, 1)
        self._canvas = PageCanvas()
        self._canvas.area_drawn.connect(self.add_area)
        scroll = QScrollArea()
        scroll.setWidget(self._canvas)
        scroll.setWidgetResizable(False)
        if self._doc is not None:
            left.addWidget(scroll, 1)

        nav = QHBoxLayout()
        self._btn_prev = QPushButton("◀")
        self._btn_prev.clicked.connect(self.previous_page)
        self._label_page = QLabel()
        self._btn_next = QPushButton("▶")
        self._btn_next.clicked.connect(self.next_page)
        self._btn_draw = QPushButton("Tarjar área com o mouse")
        self._btn_draw.setCheckable(True)
        self._btn_draw.toggled.connect(self._set_draw_mode)
        self._btn_undo = QPushButton("Desfazer área")
        self._btn_undo.clicked.connect(self.undo_area)
        for widget in (self._btn_prev, self._label_page, self._btn_next):
            nav.addWidget(widget)
        nav.addStretch()
        nav.addWidget(self._btn_draw)
        nav.addWidget(self._btn_undo)
        if self._doc is not None:
            left.addLayout(nav)
        body.addLayout(left, 3)

        right = QVBoxLayout()
        right.addWidget(self._title("Tarjado automaticamente"))
        self._label_summary = QLabel(self._format_summary())
        self._label_summary.setWordWrap(True)
        right.addWidget(self._label_summary)

        right.addWidget(self._title("Possíveis nomes não confirmados — marque para tarjar"))
        self._list = QListWidget()
        for candidate in self._request.candidates:
            pages = ", ".join(map(str, candidate.pages))
            item = QListWidgetItem(f"{candidate.text} (pág. {pages})" if pages else candidate.text)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Unchecked)
            item.setData(Qt.UserRole, candidate)
            self._list.addItem(item)
        self._list.itemDoubleClicked.connect(self._jump_to_candidate)
        if not self._request.candidates:
            self._list.addItem("Nenhuma suspeita encontrada.")
        right.addWidget(self._list, 1)

        right.addWidget(self._title("Imagens"))
        self._label_images = QLabel(self._format_images())
        self._label_images.setWordWrap(True)
        right.addWidget(self._label_images)
        body.addLayout(right, 2)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancelar")
        cancel.clicked.connect(self.reject)
        approve = QPushButton("Aprovar e enviar")
        approve.setDefault(True)
        approve.setStyleSheet(
            f"background: {Colors.Primary.name()}; color: white; padding: 6px 16px; border-radius: 6px;")
        approve.clicked.connect(self.approve)
        buttons.addWidget(cancel)
        buttons.addWidget(approve)
        root.addLayout(buttons)

    @staticmethod
    def _title(text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet(f"font-weight: bold; color: {Colors.TextPrimary.name()};")
        return label

    def _format_summary(self) -> str:
        by_type = self._request.summary.get("by_type", {})
        return ", ".join(f"{count} {kind}" for kind, count in by_type.items()) or "Nada."

    def _jump_to_candidate(self, item) -> None:
        candidate = item.data(Qt.UserRole)
        if candidate is not None and candidate.pages and self._doc is not None:
            self.go_to_page(candidate.pages[0] - 1)

    def _format_images(self) -> str:
        parts = []
        removed = self._request.summary.get("images_removed", 0)
        if removed:
            parts.append(f"{removed} imagens removidas do DOCX antes do envio (assinaturas, "
                         "logotipos, digitalizações), trocadas por [IMAGEM_n].")
        if self._request.ocr_pages:
            pages = ", ".join(map(str, self._request.ocr_pages))
            parts.append(f"Páginas digitalizadas, lidas por OCR: {pages}. O OCR pode errar letras "
                         "e deixar um dado sem tarja: confira cada uma com atenção.")
        if self._request.image_pages:
            pages = ", ".join(map(str, self._request.image_pages))
            parts.append(f"Páginas com imagem: {pages}. Confira assinaturas, carimbos e fotos e "
                         "desenhe uma área sobre o que precisar ser tarjado.")
        return "\n\n".join(parts) or "Nenhuma imagem nas páginas."

    # --- páginas e áreas ----------------------------------------------------

    def _render(self) -> None:
        if self._doc is None:
            return
        page = self._doc[self._page]
        self._zoom = min(PAGE_MAX_HEIGHT / page.rect.height, PAGE_MAX_WIDTH / page.rect.width)
        pix = page.get_pixmap(matrix=fitz.Matrix(self._zoom, self._zoom), alpha=False)
        image = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888).copy()
        self._canvas.setPixmap(QPixmap.fromImage(image))
        self._canvas.resize(pix.width, pix.height)
        self._canvas.overlays = [self._to_widget(area) for area in self._areas if area.page == self._page]
        self._canvas.update()
        self._label_page.setText(f"Página {self._page + 1} de {self._doc.page_count}")
        self._btn_prev.setEnabled(self._page > 0)
        self._btn_next.setEnabled(self._page < self._doc.page_count - 1)

    def _to_widget(self, area: ManualArea) -> QRect:
        x0, y0, x1, y1 = (value * self._zoom for value in area.rect)
        return QRect(round(x0), round(y0), round(x1 - x0), round(y1 - y0))

    def _set_draw_mode(self, enabled: bool) -> None:
        self._canvas.draw_mode = enabled
        self._canvas.setCursor(Qt.CrossCursor if enabled else Qt.ArrowCursor)

    def add_area(self, rect: QRect) -> None:
        rect = rect.normalized()
        rect_pdf = (rect.left() / self._zoom, rect.top() / self._zoom,
                    (rect.left() + rect.width()) / self._zoom, (rect.top() + rect.height()) / self._zoom)
        self._areas.append(ManualArea(page=self._page, rect=rect_pdf))
        self._render()

    def undo_area(self) -> None:
        if self._areas:
            self._areas.pop()
            self._render()

    def go_to_page(self, index: int) -> None:
        if self._doc is None:
            return
        self._page = max(0, min(index, self._doc.page_count - 1))
        self._render()

    def next_page(self) -> None:
        self.go_to_page(self._page + 1)

    def previous_page(self) -> None:
        self.go_to_page(self._page - 1)

    # --- decisão ------------------------------------------------------------

    def set_candidate_checked(self, index: int, checked: bool) -> None:
        self._list.item(index).setCheckState(Qt.Checked if checked else Qt.Unchecked)

    def approve(self) -> None:
        self.accept()

    def decision(self) -> ReviewDecision:
        if self.result() != QDialog.Accepted:
            return ReviewDecision.cancel()
        names = [
            self._list.item(i).data(Qt.UserRole).text
            for i in range(self._list.count())
            if self._list.item(i).data(Qt.UserRole) is not None
            and self._list.item(i).checkState() == Qt.Checked
        ]
        return ReviewDecision.approve(extra_names=names, manual_areas=self._areas)

    def done(self, result: int) -> None:
        if self._doc is not None:
            self._doc.close()
        super().done(result)

    # --- consultas usadas nos testes ------------------------------------------

    def summary_text(self) -> str:
        return self._label_summary.text()

    def candidate_texts(self) -> list[str]:
        return [self._list.item(i).text() for i in range(self._list.count())
                if self._list.item(i).data(Qt.UserRole) is not None]

    def images_text(self) -> str:
        return self._label_images.text()

    def preview_text(self) -> str:
        return self._preview.toPlainText() if self._doc is None else ""

    def page_label(self) -> str:
        return self._label_page.text()

    def zoom(self) -> float:
        return self._zoom


class ReviewBridge(QObject):
    """Leva o pedido de revisão do processamento (QThread) para a tela.

    Criada na thread da interface. ``callback`` é chamado pelo processamento e
    fica bloqueado até o usuário aprovar ou cancelar.
    """

    _requested = Signal(object)

    def __init__(self, parent_widget: QWidget | None = None):
        super().__init__()
        self._parent = parent_widget
        self._decision = ReviewDecision.cancel()
        self._requested.connect(self._show, Qt.BlockingQueuedConnection)

    def callback(self, request: ReviewRequest) -> ReviewDecision:
        self._decision = ReviewDecision.cancel()
        if QThread.currentThread() == self.thread():
            self._show(request)  # já na thread da interface: abrir direto, sem travar
        else:
            self._requested.emit(request)
        return self._decision

    def _show(self, request: ReviewRequest) -> None:
        dialog = ReviewDialog(request, self._parent)
        try:
            dialog.exec()
            self._decision = dialog.decision()
        finally:
            dialog.deleteLater()
