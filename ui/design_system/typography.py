from PySide6.QtGui import QFont

FONT_FAMILY = "Segoe UI, Cantarell, Ubuntu, sans-serif"


def get_font(size=10, bold=False):
    font = QFont()
    font.setFamily(FONT_FAMILY)
    font.setPointSize(size)
    font.setBold(bold)
    return font
