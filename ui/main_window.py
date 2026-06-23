import subprocess
from pathlib import Path

from PySide6.QtCore import (
    Qt,
    QSettings,
)
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QFrame,
    QCheckBox,
)

from processors.processor import (
    processar_arquivo,
    processar_pasta,
)

class DropArea(QFrame):

    def __init__(self):
        super().__init__()

        self.setAcceptDrops(True)
        self.setFrameShape(QFrame.Box)
        self.setFrameShadow(QFrame.Plain)

        layout = QVBoxLayout(self)

        self.label = QLabel(
            "Arraste arquivos ou pastas aqui\n\n"
            "PDF • DOCX • ODT • TXT • HTML"
        )

        self.label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.label)

    def dragEnterEvent(self, event):

        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):

        arquivos = [
            url.toLocalFile()
            for url in event.mimeData().urls()
        ]

        self.label.setText(
            "Selecionado:\n\n"
            + "\n".join(arquivos[:5])
        )


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.settings = QSettings(
            "VanglDev",
            "EraserID",
        )

        self.setWindowTitle("EraserID")
        self.resize(800, 600)

        pasta_salva = self.settings.value(
            "pasta_saida",
            str(
                Path.home()
                / "Documentos"
                / "EraserID"
            ),
        )

        self.pasta_saida = Path(
            pasta_salva
        )

        self.pasta_saida.mkdir(
            parents=True,
            exist_ok=True,
        )

        layout = QVBoxLayout(self)

        titulo = QLabel("EraserID")
        titulo.setAlignment(Qt.AlignCenter)

        layout.addWidget(titulo)

        subtitulo = QLabel(
            "Anonimização documental para IA e RAG"
        )

        subtitulo.setAlignment(Qt.AlignCenter)

        layout.addWidget(subtitulo)

        self.drop_area = DropArea()

        layout.addWidget(self.drop_area)

        self.chk_md = QCheckBox(
            "Gerar Markdown original"
        )

        self.chk_md.setChecked(True)

        layout.addWidget(self.chk_md)

        self.chk_anon = QCheckBox(
            "Gerar Markdown anonimizado"
        )

        self.chk_anon.setChecked(True)

        layout.addWidget(self.chk_anon)

        self.chk_yaml = QCheckBox(
            "Gerar YAML"
        )

        self.chk_yaml.setChecked(True)

        layout.addWidget(self.chk_yaml)
        self.lbl_saida = QLabel(
            str(self.pasta_saida)
        )

        self.lbl_saida.setWordWrap(True)

        layout.addWidget(self.lbl_saida)

        btn_saida = QPushButton(
            "Alterar pasta de saída"
        )

        btn_saida.clicked.connect(
            self.alterar_pasta_saida
        )

        layout.addWidget(btn_saida)

        btn_arquivo = QPushButton(
            "Selecionar Arquivos"
        )

        btn_arquivo.clicked.connect(
            self.selecionar_arquivo
        )

        layout.addWidget(btn_arquivo)

        btn_pasta = QPushButton(
            "Processar Pasta"
        )

        btn_pasta.clicked.connect(
            self.selecionar_pasta
        )

        layout.addWidget(btn_pasta)

        btn_resultados = QPushButton(
            "Abrir Resultados"
        )

        btn_resultados.clicked.connect(
            self.abrir_resultados
        )

        layout.addWidget(btn_resultados)

        self.status = QLabel("Pronto.")

        self.status.setAlignment(
            Qt.AlignCenter
        )

        layout.addWidget(self.status)

        self.setStyleSheet(
            """
            QWidget {
                background: #FAFAFA;
                color: #1F2937;
                font-size: 14px;
            }

            QPushButton {
                background: #0F766E;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
            }

            QPushButton:hover {
                background: #115E59;
            }
            """
        )

    def alterar_pasta_saida(self):

        pasta = QFileDialog.getExistingDirectory(
            self,
            "Selecionar pasta de saída",
            str(self.pasta_saida),
        )

        if not pasta:
            return

        self.pasta_saida = Path(pasta)

        self.settings.setValue(
            "pasta_saida",
            str(self.pasta_saida),
        )

        self.lbl_saida.setText(
            str(self.pasta_saida)
        )

    def abrir_resultados(self):

        subprocess.Popen(
            [
                "xdg-open",
                str(self.pasta_saida),
            ]
        )        
    def selecionar_pasta(self):

        pasta = QFileDialog.getExistingDirectory(
            self,
            "Selecionar pasta para processamento",
        )

        if not pasta:
            return

        self.status.setText(
            "Processando pasta..."
        )

        try:

            resultado = processar_pasta(
                pasta,
                gerar_md=self.chk_md.isChecked(),
                gerar_anon=self.chk_anon.isChecked(),
                gerar_yaml=self.chk_yaml.isChecked(),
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
            "Selecionar documentos",
        )

        if not arquivos:
            return

        arquivo = arquivos[0]

        self.status.setText(
            "Convertendo..."
        )

        try:

            resultado = processar_arquivo(
                arquivo,
                gerar_md=self.chk_md.isChecked(),
                gerar_anon=self.chk_anon.isChecked(),
                gerar_yaml=self.chk_yaml.isChecked(),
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

            if not mensagens:
                mensagens.append(
                    "✓ Processamento concluído"
                )

            self.status.setText(
                "\n".join(mensagens)
            )

        except Exception as e:

            self.status.setText(
                f"Erro:\n{e}"
            )
    def atualizar_status(self, mensagem):

        self.status.setText(
            mensagem
        )

        self.status.repaint()

    def closeEvent(self, event):

        self.atualizar_status(
            "Encerrando..."
        )

        event.accept()                