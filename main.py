import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from resources import resource_path
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    app.setWindowIcon(
        QIcon(resource_path("icon.png"))
    )

    janela = MainWindow()
    janela.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
