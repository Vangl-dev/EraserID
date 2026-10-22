"""Menu de contexto do Dolphin: tipos de arquivo iguais aos que o app aceita."""

from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).parents[2]
SERVICEMENU = ROOT / "packaging" / "linux" / "eraserid-servicemenu.desktop"

SUPORTADOS = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.template",
    "application/vnd.ms-word.document.macroEnabled.12",
    "application/msword",
    "application/vnd.oasis.opendocument.text",
    "application/vnd.oasis.opendocument.text-template",
    "application/rtf", "text/rtf", "text/plain", "text/html",
}


def _mime_types() -> set[str]:
    line = next(l for l in SERVICEMENU.read_text().splitlines() if l.startswith("MimeType="))
    return {m for m in line.removeprefix("MimeType=").split(";") if m}


def test_menu_aparece_so_para_formatos_aceitos():
    assert _mime_types() == SUPORTADOS


def test_menu_nao_oferece_formatos_que_seriam_recusados():
    recusados = {"image/png", "image/jpeg", "image/tiff", "application/vnd.ms-excel",
                 "application/vnd.ms-powerpoint"}
    assert not _mime_types() & recusados


def test_acoes_chamam_o_lancador_com_o_modo_certo():
    text = SERVICEMENU.read_text()
    assert "eraserid-launcher.sh --markdown %f" in text
    assert "eraserid-launcher.sh --anonymize %f" in text


def test_lancador_abre_a_janela_do_dolphin_com_o_arquivo(tmp_path):
    from cli import run

    source = tmp_path / "peticao.odt"
    source.touch()
    with patch("ui.progress_window.main", return_value=0) as gui:
        assert run(["--gui", "--anonymize", str(source)]) == 0

    assert gui.call_args.args[0] == ["--anonymize", str(source)]


def _install(script: str, home: Path) -> None:
    import os
    import subprocess

    subprocess.run(["bash", str(ROOT / "packaging" / "linux" / script)], check=True,
                   capture_output=True, env={**os.environ, "HOME": str(home)})


def test_bug_015_instalador_do_dolphin_aponta_para_o_lancador_que_existe(tmp_path):
    _install("install-servicemenu.sh", tmp_path)

    installed = (tmp_path / ".local/share/kio/servicemenus/EraserID.desktop").read_text()
    commands = [l.split("=", 1)[1].split()[0] for l in installed.splitlines() if l.startswith("Exec=")]
    assert commands and all(Path(c).is_file() for c in commands), commands


def test_bug_015_instalador_do_menu_de_aplicativos_aponta_para_o_projeto(tmp_path):
    _install("install.sh", tmp_path)

    installed = (tmp_path / ".local/share/applications/eraserid.desktop").read_text()
    assert f'Exec=bash "{ROOT}/run.sh"' in installed
    assert f"Path={ROOT}" in installed
    assert (tmp_path / ".local/share/icons/hicolor/256x256/apps/eraserid.png").is_file()
