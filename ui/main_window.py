import subprocess
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QFrame,
    QCheckBox,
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

        layout = QVBoxLayout(self)

        self.label = QLabel(
            "Arraste arquivos ou pastas aqui\n\nPDF • DOCX • ODT • TXT"
        )

        self.label.setAlignment(Qt.AlignCenter)
        self.setFrameShape(QFrame.Box)
        self.setFrameShadow(QFrame.Plain)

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

        layout = QVBoxLayout(self)

        titulo = QLabel("EraserID")

        subtitulo = QLabel(
            "Anonimização e preparação documental"
        )

        subtitulo.setAlignment(
            Qt.AlignCenter
        )

        layout.addWidget(subtitulo)
        titulo.setAlignment(Qt.AlignCenter)

        layout.addWidget(titulo)

        subtitulo = QLabel("Anonimização documental para IA e RAG")
        subtitulo.setAlignment(Qt.AlignCenter)

        layout.addWidget(subtitulo)

        self.drop_area = DropArea()
        layout.addWidget(self.drop_area)

        self.chk_md = QCheckBox(
            "Gerar Markdown Original"
        )

        self.chk_md.setChecked(True)

        layout.addWidget(self.chk_md)

        self.chk_anon = QCheckBox(
            "Gerar Markdown Anonimizado"
        )

        self.chk_anon.setChecked(True)

        layout.addWidget(self.chk_anon)

        self.chk_yaml = QCheckBox(
            "Gerar YAML"
        )

        self.chk_yaml.setChecked(True)

        layout.addWidget(self.chk_yaml)

        btn_arquivo = QPushButton("Selecionar Arquivos")
        btn_arquivo.clicked.connect(self.selecionar_arquivo)

        layout.addWidget(btn_arquivo)

        btn_pasta = QPushButton("Selecionar Pasta")
        btn_pasta.clicked.connect(self.selecionar_pasta)

        btn_resultados = QPushButton(
            "Abrir Resultados"
        )

        btn_resultados.clicked.connect(
            self.abrir_resultados
        )

        layout.addWidget(btn_resultados)

        layout.addWidget(btn_pasta)
        btn_resultados = QPushButton(
            "Abrir Resultados"
        )

        btn_resultados.clicked.connect(
            self.abrir_resultados
        )

        layout.addWidget(
            btn_resultados
        )


        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.status)
    def abrir_resultados(self):
        subprocess.Popen(
            ["xdg-open", "output"]
        )    
    def abrir_resultados(self):
        subprocess.Popen(
            ["xdg-open", "output"]
        )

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
                pasta,
                gerar_md = self.chk_md.isChecked(),
                gerar_anon = self.chk_anon.isChecked(),
                gerar_yaml = self.chk_yaml.isChecked(),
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
                arquivo,
                gerar_md = self.chk_md.isChecked(),
                gerar_anon = self.chk_anon.isChecked(),
                gerar_yaml = self.chk_yaml.isChecked(),
            )

            mensagens = []

            if "markdown" in resultado:
                mensagens.append(
                    "✓ Markdown original"
                )

            if "anon" in resultado:
                mensagens.append(
                    "✓ Markdown anonimizado"
                )

            if "yaml" in resultado:
                mensagens.append(
                    "✓ YAML"
                )

            self.status.setText(
                "\n".join(mensagens)
            )

        except Exception as e:
            self.status.setText(
                f"Erro:\n{e}"
            )

        