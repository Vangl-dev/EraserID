"""Conversão local de ODT, DOC, DOTX e RTF via LibreOffice (cópia temporária em DOCX)."""

import shutil
import subprocess
from pathlib import Path

import pytest

from src.connectors.local import libreoffice_connector
from src.connectors.local.libreoffice_connector import LibreOfficeConnector

docx = pytest.importorskip("docx")  # python-docx monta o DOCX que o LibreOffice "devolve"


def _fake_soffice(calls: list):
    """Simula o LibreOffice: grava um DOCX na pasta de saída pedida."""
    def run(command, **kwargs):
        calls.append((command, kwargs))
        outdir = Path(command[command.index("--outdir") + 1])
        source = Path(command[-1])
        document = docx.Document()
        document.add_paragraph("Requerente: MARIANA SOUZA FERREIRA, brasileira.")
        document.save(outdir / f"{source.stem}.docx")
        return subprocess.CompletedProcess(command, 0, "", "")
    return run


@pytest.fixture
def connector(monkeypatch):
    monkeypatch.setattr(libreoffice_connector, "find_soffice", lambda: "/usr/bin/soffice")
    return LibreOfficeConnector()


@pytest.mark.parametrize("nome", ["a.odt", "a.ott", "a.doc", "a.dot", "a.dotx", "a.docm", "a.rtf", "A.ODT"])
def test_aceita_formatos_de_texto_do_libreoffice_e_do_word_antigo(connector, nome):
    assert connector.can_process(Path(nome))


@pytest.mark.parametrize("nome", ["a.docx", "a.pdf", "a.txt"])
def test_nao_assume_formatos_de_outros_conectores(connector, nome):
    assert not connector.can_process(Path(nome))


def test_converte_copia_temporaria_e_devolve_o_markdown(connector, monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(subprocess, "run", _fake_soffice(calls))
    source = tmp_path / "peticao.odt"
    source.write_bytes(b"conteudo original")

    result = connector.process(source)

    assert "MARIANA SOUZA FERREIRA" in result.content
    assert result.original_path == source
    assert source.read_bytes() == b"conteudo original"  # original intacto
    command, kwargs = calls[0]
    assert command[:2] == ["/usr/bin/soffice", "--headless"]
    assert ["--convert-to", "docx"] == command[command.index("--convert-to"):command.index("--convert-to") + 2]
    assert command[-1] == str(source.resolve())
    assert kwargs["timeout"] == connector.timeout and "shell" not in kwargs


def test_perfil_e_copia_temporaria_sao_apagados(connector, monkeypatch, tmp_path):
    """O perfil do LibreOffice guarda "documentos recentes": não pode sobrar."""
    calls = []
    monkeypatch.setattr(subprocess, "run", _fake_soffice(calls))
    source = tmp_path / "peticao.odt"
    source.write_bytes(b"x")

    connector.process(source)

    command, _ = calls[0]
    profile = next(arg for arg in command if arg.startswith("-env:UserInstallation="))
    workdir = Path(command[command.index("--outdir") + 1]).parent
    assert profile.startswith("-env:UserInstallation=file://") and str(workdir) in profile
    assert not workdir.exists()


def test_sem_libreoffice_pede_para_salvar_como_pdf_ou_docx(monkeypatch, tmp_path):
    monkeypatch.setattr(libreoffice_connector, "find_soffice", lambda: None)
    source = tmp_path / "peticao.odt"
    source.write_bytes(b"x")

    with pytest.raises(ValueError, match=r"^Formato não suportado: \.odt precisa do LibreOffice"):
        LibreOfficeConnector().process(source)


def test_falha_do_libreoffice_vira_mensagem_clara(connector, monkeypatch, tmp_path):
    monkeypatch.setattr(subprocess, "run",
                        lambda command, **kw: subprocess.CompletedProcess(command, 1, "", "erro"))
    source = tmp_path / "peticao.doc"
    source.write_bytes(b"x")

    with pytest.raises(ValueError, match=r"^Falha na conversão local: o LibreOffice não converteu"):
        connector.process(source)


def test_tempo_esgotado_vira_mensagem_clara(connector, monkeypatch, tmp_path):
    def run(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])
    monkeypatch.setattr(subprocess, "run", run)
    source = tmp_path / "peticao.odt"
    source.write_bytes(b"x")

    with pytest.raises(ValueError, match=r"^Falha na conversão local: .*demorou mais de"):
        connector.process(source)


@pytest.mark.skipif(shutil.which("soffice") is None, reason="LibreOffice não instalado")
def test_odt_de_verdade_e_convertido_e_anonimizado_sem_mineru(tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    from src.bootstrap import create_services
    from src.engines.mineru_engine import MinerUClient

    monkeypatch.setattr(MinerUClient, "convert", MagicMock(side_effect=AssertionError("enviou")))
    document = docx.Document()
    document.add_paragraph("Requerente: MARIANA SOUZA FERREIRA, brasileira, CPF 123.456.789-09.")
    document.save(tmp_path / "base.docx")
    subprocess.run(["soffice", "--headless", "--norestore",
                    f"-env:UserInstallation={(tmp_path / 'perfil').as_uri()}",
                    "--convert-to", "odt", "--outdir", str(tmp_path), str(tmp_path / "base.docx")],
                   capture_output=True, timeout=120, check=True)

    create_services().process_file(tmp_path / "base.odt", "anonymization", {
        "conversion_engine": "mineru", "output_path": tmp_path,
        "exports": {"markdown": True, "anonymized": True},
    })

    anon = (tmp_path / "base_anon.md").read_text(encoding="utf-8")
    assert "123.456.789-09" not in anon and "MARIANA" not in anon
    assert "[CPF_001]" in anon
