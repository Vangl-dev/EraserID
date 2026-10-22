"""Conversão local de ODT, DOC, DOTX e RTF via LibreOffice.

O LibreOffice, em segundo plano, gera uma cópia DOCX numa pasta temporária;
a cópia segue pelo MarkItDown e a pasta é apagada no fim. O arquivo original
não é alterado e nada sai do computador.

Cada conversão usa um perfil temporário do LibreOffice: o perfil guarda a lista
de documentos recentes (nome e pasta do arquivo), que não pode ficar gravada.
Isso também evita conflito com um LibreOffice aberto pelo usuário.
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from src.connectors.local.markitdown_connector import MarkItDownConnector
from src.core.capabilities import Capability
from src.core.models.document import DocumentResult

SUPPORTED_SUFFIXES = frozenset({".odt", ".ott", ".doc", ".dot", ".dotx", ".docm", ".rtf"})
DEFAULT_TIMEOUT = 120  # segundos

_WINDOWS_PATHS = (
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
)


def find_soffice() -> str | None:
    """Caminho do executável do LibreOffice, ou None se não estiver instalado."""
    for name in ("soffice", "libreoffice"):
        found = shutil.which(name)
        if found:
            return found
    if os.name == "nt":
        return next((path for path in _WINDOWS_PATHS if Path(path).is_file()), None)
    return None


def convert_to_docx(file_path: Path, workdir: Path, timeout: int = DEFAULT_TIMEOUT) -> Path:
    """Cópia DOCX de ``file_path`` em ``workdir``, com perfil temporário do LibreOffice.

    Raises:
        ValueError: LibreOffice ausente, demorado demais ou sem conseguir converter.
    """
    suffix = file_path.suffix.lower()
    soffice = find_soffice()
    if soffice is None:
        raise ValueError(
            f"Formato não suportado: {suffix} precisa do LibreOffice instalado. "
            "Instale o LibreOffice ou salve o documento como PDF ou DOCX."
        )
    outdir = workdir / "saida"
    outdir.mkdir(parents=True, exist_ok=True)
    command = [
        soffice, "--headless", "--norestore", "--nologo", "--nolockcheck",
        f"-env:UserInstallation={(workdir / 'perfil').as_uri()}",
        "--convert-to", "docx", "--outdir", str(outdir),
        str(file_path.resolve()),
    ]
    try:
        subprocess.run(command, capture_output=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as exc:
        raise ValueError(
            f"Falha na conversão local: o LibreOffice demorou mais de {timeout} s "
            f"para converter o {suffix}."
        ) from exc
    converted = outdir / f"{file_path.stem}.docx"
    if not converted.is_file():
        raise ValueError(
            f"Falha na conversão local: o LibreOffice não converteu o {suffix}. "
            "Abra o documento, salve como PDF ou DOCX e tente de novo."
        )
    return converted


class LibreOfficeConnector:
    def __init__(self, markdown_connector: MarkItDownConnector | None = None,
                 timeout: int = DEFAULT_TIMEOUT):
        self._markdown = markdown_connector or MarkItDownConnector()
        self.timeout = timeout

    @property
    def name(self) -> str:
        return "LibreOffice"

    @property
    def capabilities(self) -> set[Capability]:
        return {Capability.ODT, Capability.MARKDOWN, Capability.TEXT_EXTRACTION}

    def connect(self) -> bool:
        return True

    def can_process(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in SUPPORTED_SUFFIXES

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        with tempfile.TemporaryDirectory(prefix="eraserid-") as workdir:
            converted = convert_to_docx(file_path, Path(workdir), self.timeout)
            result = self._markdown.process(converted)

        return DocumentResult(
            original_path=file_path,
            content=result.content,
            metadata={"connector": f"{self.name} + {self._markdown.name}"},
            metrics=result.metrics,
        )

    def disconnect(self) -> None:
        pass
