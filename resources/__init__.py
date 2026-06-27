import sys
from pathlib import Path


def resource_path(relative_path):
    base = Path(__file__).resolve().parent

    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    elif "flatpak" in sys.prefix.lower():
        base = Path(sys.prefix) / "share" / "eraserid"

    return str(base / relative_path)
