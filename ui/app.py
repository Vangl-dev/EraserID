import sys

from PySide6.QtGui import QIcon, QPalette, QColor
from PySide6.QtWidgets import QApplication

from resources import resource_path
from ui.main_window import MainWindow
from src.bootstrap import create_services


def main():
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(resource_path("icon.png")))

    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(248, 249, 250))
    palette.setColor(QPalette.WindowText, QColor(17, 24, 39))
    palette.setColor(QPalette.Base, QColor(255, 255, 255))
    palette.setColor(QPalette.AlternateBase, QColor(248, 249, 250))
    palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText, QColor(17, 24, 39))
    palette.setColor(QPalette.Text, QColor(17, 24, 39))
    palette.setColor(QPalette.Button, QColor(255, 255, 255))
    palette.setColor(QPalette.ButtonText, QColor(17, 24, 39))
    palette.setColor(QPalette.BrightText, QColor(220, 38, 38))
    palette.setColor(QPalette.Link, QColor(37, 99, 235))
    palette.setColor(QPalette.Highlight, QColor(37, 99, 235))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(156, 163, 175))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(156, 163, 175))
    app.setPalette(palette)

    processing_service = create_services()
    janela = MainWindow(processing_service)
    janela.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
