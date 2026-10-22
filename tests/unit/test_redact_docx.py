"""Tarja direto no DOCX, antes de enviar ao MinerU (etapa 8)."""

import html
import io
import re
import zipfile
from pathlib import Path

import pytest

docx = pytest.importorskip("docx")  # python-docx monta os DOCX fictícios
from docx.opc.constants import RELATIONSHIP_TYPE as RT  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

from src.document_pipeline.redact import RedactionLeakError, RedactionUnsupportedError  # noqa: E402
from src.document_pipeline.redact_docx import docx_text, redact_docx  # noqa: E402

CPF = "123.456.789-09"
EMAIL = "mariana.ferreira@exemplo.com.br"
NOME = "MARIANA SOUZA FERREIRA"


def _all_xml(path: Path) -> str:
    """Todo o conteúdo do pacote, com entidades desfeitas: texto e atributos."""
    with zipfile.ZipFile(path) as package:
        return html.unescape(" ".join(
            package.read(name).decode("utf-8", errors="replace")
            for name in package.namelist() if name.endswith((".xml", ".rels"))
        ))


def _add_hyperlink(paragraph, url: str, text: str) -> None:
    rel = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rel)
    run = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = text
    run.append(t)
    link.append(run)
    paragraph._p.append(link)


def _add_deleted_text(paragraph, text: str, author: str) -> None:
    deleted = OxmlElement("w:del")
    deleted.set(qn("w:id"), "90")
    deleted.set(qn("w:author"), author)
    run = OxmlElement("w:r")
    t = OxmlElement("w:delText")
    t.text = text
    run.append(t)
    deleted.append(run)
    paragraph._p.append(deleted)


def _png() -> bytes:
    import fitz

    pixmap = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 20, 10), False)
    pixmap.set_rect(pixmap.irect, (30, 30, 30))
    return pixmap.tobytes("png")


@pytest.fixture
def peticao(tmp_path) -> Path:
    document = docx.Document()
    document.core_properties.author = "Helena Duarte Ribeiro"
    document.core_properties.last_modified_by = "Helena Duarte Ribeiro"
    document.core_properties.title = f"Cobrança - {NOME}"
    document.sections[0].header.paragraphs[0].text = f"Cliente: {NOME}"
    document.sections[0].footer.paragraphs[0].text = f"CPF {CPF}"

    paragraph = document.add_paragraph("Requerente: ")
    paragraph.add_run("MARIANA ").bold = True  # nome partido em trechos com formatação diferente
    paragraph.add_run("SOUZA FERR")
    paragraph.add_run("EIRA, brasileira, CPF ")
    paragraph.add_run(CPF)
    paragraph.add_run(", e-mail ")
    _add_hyperlink(paragraph, f"mailto:{EMAIL}", EMAIL)

    revised = document.add_paragraph("Nos termos do art. 389 do Código Civil, requer a procedência. ")
    _add_deleted_text(revised, "Texto removido citando Roberto Alves Camargo, CPF 987.654.321-00.",
                      author="Roberto Alves Camargo")
    document.add_comment(revised.runs[0], text=f"Conferir dados de {NOME}", author="Helena Duarte Ribeiro")
    document.add_picture(io.BytesIO(_png()))

    path = tmp_path / "peticao.docx"
    document.save(path)
    return path


def test_dados_somem_de_todo_o_pacote(peticao, tmp_path):
    result = redact_docx(peticao, tmp_path / "tarjado.docx")

    everything = _all_xml(result.path)
    for dado in (CPF, EMAIL, "MARIANA", "FERREIRA", "FERR", "Helena Duarte", "Roberto Alves",
                 "987.654.321-00"):
        assert dado not in everything, dado


def test_placeholders_e_conteudo_juridico_ficam_no_texto(peticao, tmp_path):
    result = redact_docx(peticao, tmp_path / "tarjado.docx")

    text = docx_text(result.path)
    assert "Requerente: [REQUERENTE_001], brasileira, CPF [CPF_001]" in text
    assert "art. 389 do Código Civil" in text
    assert result.mapping[CPF] == "[CPF_001]"


def test_formatacao_do_primeiro_trecho_e_mantida(peticao, tmp_path):
    result = redact_docx(peticao, tmp_path / "tarjado.docx")

    runs = docx.Document(result.path).paragraphs[0].runs
    bold = next(run for run in runs if "[REQUERENTE_001]" in run.text)
    assert bold.bold is True


def test_alteracoes_controladas_comentarios_e_metadados_sao_removidos(peticao, tmp_path):
    result = redact_docx(peticao, tmp_path / "tarjado.docx")

    with zipfile.ZipFile(result.path) as package:
        names = package.namelist()
        document_xml = package.read("word/document.xml").decode()
    assert not any(name.startswith("word/comments") for name in names)
    assert "w:del " not in document_xml and "w:delText" not in document_xml
    properties = docx.Document(result.path).core_properties
    assert properties.author == "" and properties.last_modified_by == "" and properties.title == ""


def test_imagens_sao_removidas_e_marcadas(peticao, tmp_path):
    result = redact_docx(peticao, tmp_path / "tarjado.docx")

    with zipfile.ZipFile(result.path) as package:
        assert not any(name.startswith("word/media/") for name in package.namelist())
    assert "[IMAGEM_001]" in docx_text(result.path)
    assert result.images_removed == 1


def test_nome_marcado_na_revisao_entra_na_tarja(tmp_path):
    document = docx.Document()
    document.add_paragraph("A entrega foi acompanhada por Zenwal Montalvo Tordesi, que assinou.")
    source = tmp_path / "ata.docx"
    document.save(source)

    result = redact_docx(source, tmp_path / "tarjado.docx", extra_names=["Zenwal Montalvo Tordesi"])

    assert "Zenwal" not in _all_xml(result.path)


def test_original_nao_e_alterado(peticao, tmp_path):
    before = peticao.read_bytes()

    redact_docx(peticao, tmp_path / "tarjado.docx")

    assert peticao.read_bytes() == before


def test_vazamento_bloqueia_e_apaga_a_copia(peticao, tmp_path, monkeypatch):
    monkeypatch.setattr("src.document_pipeline.redact_docx._replace_in_paragraphs", lambda *_: 0)
    destination = tmp_path / "tarjado.docx"

    with pytest.raises(RedactionLeakError, match="bloqueado"):
        redact_docx(peticao, destination)
    assert not destination.exists()


def test_arquivo_que_nao_e_docx_e_recusado(tmp_path):
    fake = tmp_path / "falso.docx"
    fake.write_bytes(b"isto nao e um zip")

    with pytest.raises(RedactionUnsupportedError, match="DOCX"):
        redact_docx(fake, tmp_path / "tarjado.docx")


def test_texto_do_docx_para_revisao(peticao):
    text = docx_text(peticao)

    assert "Requerente: MARIANA SOUZA FERREIRA, brasileira" in text
    assert "Cliente: MARIANA SOUZA FERREIRA" in text  # cabeçalho também
    assert re.search(r"Texto removido citando", text) is None  # texto excluído não é conteúdo


# --- Integração: revisão e envio ao MinerU, só com a opção ligada ---------------


def _capture_upload(monkeypatch):
    from src.engines.mineru_engine import MinerUClient

    sent = {}

    def fake_convert(self, file_path):
        sent["name"] = file_path.name
        sent["all"] = _all_xml(file_path)
        return "# Petição\n\n" + docx_text(file_path)

    monkeypatch.setattr(MinerUClient, "convert", fake_convert)
    return sent


def test_pedido_de_revisao_do_docx_traz_o_texto_tarjado(peticao, tmp_path):
    from src.document_pipeline.review import build_docx_review_request

    result = redact_docx(peticao, tmp_path / "tarjado.docx")
    request = build_docx_review_request(peticao, result)

    assert request.redacted_pdf is None
    assert "Requerente: [REQUERENTE_001]" in request.text_preview
    assert CPF not in request.text_preview
    assert request.summary["images_removed"] == 1


def test_sem_a_opcao_o_docx_nao_vai_ao_mineru():
    from src.engines.mineru_engine import MinerUEngine

    assert not MinerUEngine().can_convert(Path("peticao.docx"))
    assert MinerUEngine(include_documents=True).can_convert(Path("peticao.docx"))
    assert MinerUEngine(include_documents=True).can_convert(Path("peticao.odt"))


def test_com_a_opcao_o_mineru_so_recebe_o_docx_tarjado(peticao, monkeypatch):
    from src.document_pipeline.review import ReviewDecision
    from src.engines.mineru_engine import MinerUEngine

    sent = _capture_upload(monkeypatch)
    seen = {}

    def review(request):
        seen["preview"] = request.text_preview
        return ReviewDecision.approve()

    result = MinerUEngine(include_documents=True, review_callback=review).convert(peticao)

    assert sent["name"] != peticao.name and sent["name"].endswith(".docx")
    for dado in (CPF, EMAIL, "MARIANA", "Helena Duarte", "Roberto Alves"):
        assert dado not in sent["all"], dado
    assert "[REQUERENTE_001]" in seen["preview"]
    assert result.mapping[CPF] == "[CPF_001]"


def test_docx_sem_revisao_aprovada_nao_e_enviado(peticao, monkeypatch):
    from src.document_pipeline.review import ReviewCancelled, ReviewDecision
    from src.engines.mineru_engine import MinerUEngine

    sent = _capture_upload(monkeypatch)

    with pytest.raises(ReviewCancelled):
        MinerUEngine(include_documents=True,
                     review_callback=lambda request: ReviewDecision.cancel()).convert(peticao)
    assert sent == {}


def test_pipeline_so_usa_o_mineru_para_docx_com_a_opcao(peticao, tmp_path, monkeypatch):
    from src.bootstrap import create_services
    from src.document_pipeline.review import ReviewDecision

    sent = _capture_upload(monkeypatch)
    config = {"conversion_engine": "mineru", "output_path": tmp_path,
              "exports": {"markdown": True, "anonymized": True},
              "review_callback": lambda request: ReviewDecision.approve()}

    create_services().process_file(peticao, "anonymization", config)
    assert sent == {}  # padrão: conversão local

    create_services().process_file(peticao, "anonymization", {**config, "mineru_documents": True})
    assert sent["name"].endswith(".docx")
    anon = (tmp_path / "peticao_anon.md").read_text(encoding="utf-8")
    assert CPF not in anon and "[CPF_001]" in anon


@pytest.mark.skipif(__import__("shutil").which("soffice") is None, reason="LibreOffice não instalado")
def test_odt_vira_docx_e_e_tarjado_antes_do_envio(peticao, tmp_path, monkeypatch):
    import subprocess

    from src.document_pipeline.review import ReviewDecision
    from src.engines.mineru_engine import MinerUEngine

    subprocess.run(["soffice", "--headless", "--norestore",
                    f"-env:UserInstallation={(tmp_path / 'perfil').as_uri()}",
                    "--convert-to", "odt", "--outdir", str(tmp_path), str(peticao)],
                   capture_output=True, timeout=120, check=True)
    sent = _capture_upload(monkeypatch)

    MinerUEngine(include_documents=True,
                 review_callback=lambda request: ReviewDecision.approve()).convert(tmp_path / "peticao.odt")

    assert sent["name"].endswith(".docx")
    assert CPF not in sent["all"] and "MARIANA" not in sent["all"]
