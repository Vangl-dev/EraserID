"""Regras de não regressão dos bugs registrados em docs/BUGS.md.

Cada teste leva o ID do bug no nome. Bugs abertos usam ``xfail(strict=True)``:
o teste passa enquanto o bug existe e FALHA quando ele for corrigido. Ao
corrigir, remova o marcador ``xfail`` e atualize o status em docs/BUGS.md.
"""

import io
from pathlib import Path
from unittest.mock import MagicMock, patch

import fitz
import pytest
import requests

from src.document_pipeline.anonymize import anonymize_markdown
from src.document_pipeline.redact import redact_pdf
from src.document_pipeline.validate import save_validation_report, validate_markdown
from src.engines.mineru_engine import MinerUClient

CPF = "123.456.789-09"  # fictício


def _pdf(path: Path, text: str, width: float = 260) -> Path:
    with fitz.open() as doc:
        doc.new_page().insert_textbox(fitz.Rect(72, 72, 72 + width, 500), text, fontsize=10)
        doc.save(path)
    return path


def _text(path: Path) -> str:
    with fitz.open(path) as doc:
        return " ".join(" ".join(page.get_text() for page in doc).split())


# --- Corrigidos: proteção que faltava -------------------------------------


def test_sec_003_anexo_e_link_sao_removidos_da_copia_enviada(tmp_path):
    source = tmp_path / "anexo.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(72, 72, 400, 400), f"CPF {CPF}", fontsize=10)
        page.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(72, 72, 200, 90),
                          "uri": "https://exemplo.com/cliente"})
        doc.embfile_add("dados.txt", f"CPF {CPF}".encode())
        doc.save(source)

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    with fitz.open(result.pdf_path) as doc:
        assert doc.embfile_count() == 0
        assert doc[0].get_links() == []


def test_sec_004_modo_standard_tambem_esconde_o_nome_do_arquivo():
    client = MinerUClient(api_key="chave-de-teste", api_url="https://mineru.net/api/v4")
    client._session = MagicMock()
    response = MagicMock(status_code=200)
    response.json.return_value = {"code": 0, "data": {"batch_id": "b", "file_urls": ["https://u.test/f"]}}
    client._session.request.return_value = response

    client._request_upload_url(Path("Processo Mariana Souza.pdf"))

    sent_name = client._session.request.call_args.kwargs["json"]["files"][0]["name"]
    assert "Mariana" not in sent_name
    assert sent_name.endswith(".pdf")


def test_sec_007_email_partido_no_fim_da_linha_e_tarjado(tmp_path):
    email = "mariana.ferreira@exemplo.com.br"
    # Coluna estreita: o e-mail quebra entre "exemplo" e ".com.br".
    source = _pdf(tmp_path / "estreito.pdf", f"Contato: e-mail {email}, telefone.", width=120)

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    final = _text(result.pdf_path).casefold()
    assert "mariana.ferreira" not in final
    assert result.mapping[email] in _text(result.pdf_path)


# --- Abertos: o teste passa enquanto o bug existir --------------------------


@pytest.mark.xfail(strict=True, reason="ANON-001 aberto: anonimizador oficial não detecta OAB")
def test_anon_001_numero_da_oab_e_anonimizado():
    assert "123.456" not in anonymize_markdown("Advogada OAB/SP 123.456").content


@pytest.mark.xfail(strict=True, reason="ANON-003 aberto: nome de 2 palavras sem rótulo")
def test_anon_003_nome_de_duas_palavras_na_qualificacao_e_anonimizado():
    content = anonymize_markdown(f"MARIA SILVA, brasileira, casada, CPF {CPF}").content
    assert "MARIA SILVA" not in content


@pytest.mark.xfail(strict=True, reason="OBS-4 aberto: rótulo com IGNORECASE aceita qualquer palavra")
def test_obs_4_rotulo_processual_nao_marca_frase_comum_como_pessoa():
    assert anonymize_markdown("O autor pede tutela urgente.").content == "O autor pede tutela urgente."


@pytest.mark.xfail(strict=True, reason="OBS-3 aberto: validação ignora linhas que começam com '['")
def test_obs_3_validacao_encontra_cpf_em_linha_que_comeca_com_placeholder():
    assert validate_markdown(f"[PESSOA_001], CPF {CPF}").valid is False


@pytest.mark.xfail(strict=True, reason="OBS-1 aberto: validation.json grava o dado residual em claro")
def test_obs_1_relatorio_de_validacao_nao_contem_o_dado_pessoal(tmp_path):
    report = tmp_path / "validation.json"
    save_validation_report(validate_markdown(f"Texto com CPF {CPF} esquecido."), report)
    assert CPF not in report.read_text(encoding="utf-8")


@pytest.mark.xfail(strict=True, reason="OBS-5 aberto: download sem charset quebra o join", raises=TypeError)
def test_obs_5_download_markdown_sem_charset_funciona():
    response = requests.models.Response()
    response.status_code = 200
    response.raw = io.BytesIO("# Petição".encode("utf-8"))
    response.encoding = None  # servidor não informou a codificação
    client = MinerUClient.__new__(MinerUClient)
    client._progress = None
    client._timeout = 5

    with patch("src.engines.mineru_engine.requests.get", return_value=response):
        assert client._download("https://cdn.mineru.net/full.md") == "# Petição"


def test_registro_lista_todos_os_ids_testados_aqui():
    """Todo ID usado nesta suíte precisa existir em docs/BUGS.md."""
    registry = (Path(__file__).parents[2] / "docs" / "BUGS.md").read_text(encoding="utf-8")
    for bug_id in ("SEC-003", "SEC-004", "SEC-007", "ANON-001", "ANON-003",
                   "OBS-1", "OBS-3", "OBS-4", "OBS-5"):
        assert f"**{bug_id}**" in registry, bug_id
