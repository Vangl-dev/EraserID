from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QFrame,
)

from converters.converter import (
    converter_para_markdown,
    salvar_markdown,
    salvar_markdown_anon,
)

from anonymizer.anonymizer import anonimizar

from exporters.yaml_export import (
    salvar_mapa_yaml,
)

from processors.processor import (
    processar_arquivo,
    processar_pasta,
)


class DropArea(QFrame):
    def __init__(self):
        super().__init__()

        self.setAcceptDrops(True)

        self.setStyleSheet("""
            QFrame {
                border: 2px dashed #0F766E;
                border-radius: 12px;
                background-color: white;
            }
        """)

        layout = QVBoxLayout(self)

        self.label = QLabel(
            "Arraste arquivos ou pastas aqui\n\nPDF • DOCX • ODT • TXT"
        )

        self.label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.label)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        arquivos = [url.toLocalFile() for url in event.mimeData().urls()]

        self.label.setText(
            "Selecionado:\n\n" + "\n".join(arquivos[:5])
        )


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("EraserID")
        self.resize(800, 600)

        self.setStyleSheet("""
            QWidget {
                background-color: #FAFAFA;
                color: #1F2937;
                font-size: 14px;
            }

            QPushButton {
                background-color: #0F766E;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
            }

            QPushButton:hover {
                background-color: #115E59;
            }
        """)

        layout = QVBoxLayout(self)

        titulo = QLabel("EraserID")
        titulo.setAlignment(Qt.AlignCenter)

        titulo.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            margin: 20px;
        """)

        layout.addWidget(titulo)

        subtitulo = QLabel("Anonimização documental para IA e RAG")
        subtitulo.setAlignment(Qt.AlignCenter)

        subtitulo.setStyleSheet("""
            color: #6B7280;
            margin-bottom: 15px;
        """)

        layout.addWidget(subtitulo)

        self.drop_area = DropArea()
        layout.addWidget(self.drop_area)

        btn_arquivo = QPushButton("Selecionar Arquivos")
        btn_arquivo.clicked.connect(self.selecionar_arquivo)

        layout.addWidget(btn_arquivo)

        btn_pasta = QPushButton("Selecionar Pasta")
        btn_pasta.clicked.connect(self.selecionar_pasta)

        layout.addWidget(btn_pasta)


        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.status)

    def selecionar_pasta(self):
        pasta = QFileDialog.getExistingDirectory(
            self,
            "Selecionar pasta"
        )

        if not pasta:
            return

        self.status.setText(
            "Processando pasta..."
        )

        try:
            resultado = processar_pasta(
                pasta
            )

            self.status.setText(
                f"""
    ✓ Processamento concluído

    Arquivos processados:
    {resultado["processados"]}

    Erros:
    {resultado["erros"]}
    """
            )

        except Exception as e:
            self.status.setText(
                f"Erro:\n{e}"
            )

    def selecionar_arquivo(self):
        arquivos, _ = QFileDialog.getOpenFileNames(
            self,
            "Selecionar documentos"
        )

        if not arquivos:
            return

        arquivo = arquivos[0]

        self.status.setText("Convertendo...")

        try:
            resultado = processar_arquivo(
                arquivo
            )

            self.status.setText(
                f"""
        ✓ Markdown gerado

        ✓ Markdown anonimizado

        ✓ YAML gerado

        {resultado["markdown"]}
        """
            )

        except Exception as e:
            self.status.setText(
                f"Erro:\n{e}"
            )

        