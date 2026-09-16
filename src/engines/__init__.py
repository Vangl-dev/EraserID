from src.engines.base import ConversionEngine
from src.engines.pymupdf_engine import PyMuPDFEngine
from src.engines.mineru_engine import MinerUEngine
from src.engines.ocr_engine import OCREngine

__all__ = [
    "ConversionEngine",
    "PyMuPDFEngine",
    "MinerUEngine",
    "OCREngine",
]

# Motores opcionais não devem impedir que o caminho MinerU seja importado.
try:
    from src.engines.markitdown_engine import MarkItDownEngine
except ModuleNotFoundError as exc:
    if exc.name != "markitdown":
        raise
else:
    __all__.append("MarkItDownEngine")

try:
    from src.engines.docling_engine import DoclingEngine
except ModuleNotFoundError as exc:
    if exc.name != "docling":
        raise
else:
    __all__.append("DoclingEngine")
