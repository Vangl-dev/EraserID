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
