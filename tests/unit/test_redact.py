"""Tarja local do PDF antes do envio ao MinerU."""

import shutil
from pathlib import Path
from unittest.mock import MagicMock

import fitz
import pytest

from src.core.models.document import DocumentResult
from src.document_pipeline.anonymize import anonymize_markdown, restore_placeholders
from src.document_pipeline.redact import (
    RedactionLeakError,
    RedactionUnsupportedError,
    redact_pdf,
    verify_redaction,
)
from src.engines.mineru_engine import MinerUClient, MinerUEngine
from src.services.pipeline_engine import PipelineEngine

# Dados fictícios.
CPF = "123.456.789-09"
EMAIL = "mariana.ferreira@exemplo.com.br"
NOME = "MARIANA SOUZA FERREIRA"

PETICAO = (
    f"Requerente: {NOME}, brasileira, casada, empresária, inscrita no CPF sob o nº "
    f"{CPF}, e-mail {EMAIL}. Nos termos do art. 389 do Código Civil, requer a "
    "condenação do Requerido ao pagamento do débito."
)


def _pdf(path: Path, text: str = PETICAO, width: float = 260, author: str = "") -> Path:
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(72, 72, 72 + width, 500), text, fontsize=10)
        if author:
            doc.set_metadata({"author": author, "title": f"Cobrança - {NOME}"})
        doc.save(path)
    return path


def _image_page(page: fitz.Page, rect: fitz.Rect) -> None:
    pixmap = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 50, 50), False)
    pixmap.set_rect(pixmap.irect, (200, 200, 200))
    page.insert_image(rect, pixmap=pixmap)


def _text(path: Path) -> str:
    with fitz.open(path) as doc:
        return " ".join(" ".join(page.get_text() for page in doc).split())


def test_removes_personal_data_and_writes_placeholders(tmp_path):
    source = _pdf(tmp_path / "peticao.pdf", author="Helena Duarte Ribeiro")

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    final = _text(result.pdf_path)
    assert CPF not in final
    assert EMAIL not in final
    assert "MARIANA" not in final.upper()
    assert result.mapping[CPF] in final
    assert result.mapping[EMAIL] in final
    assert "art. 389 do Código Civil" in final  # conteúdo jurídico preservado
    with fitz.open(result.pdf_path) as doc:
        assert not doc.metadata["author"]
        assert not doc.metadata["title"]


def test_name_broken_across_lines_gets_a_single_placeholder(tmp_path):
    # Coluna estreita: o nome quebra de linha, como em texto justificado.
    source = _pdf(tmp_path / "estreito.pdf", width=120)

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    final = _text(result.pdf_path)
    marker = result.mapping[NOME]
    assert "FERREIRA" not in final.upper()
    assert final.count(marker) == 1


def test_original_file_is_not_modified(tmp_path):
    source = _pdf(tmp_path / "peticao.pdf")
    before = source.read_bytes()

    redact_pdf(source, tmp_path / "tarjado.pdf")

    assert source.read_bytes() == before


def test_scanned_page_is_refused_without_ocr(tmp_path, monkeypatch):
    monkeypatch.setattr("src.document_pipeline.redact.ocr_available", lambda: False)
    source = tmp_path / "digitalizado.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        _image_page(page, page.rect)
        doc.save(source)

    with pytest.raises(RedactionUnsupportedError, match="digitalizada"):
        redact_pdf(source, tmp_path / "tarjado.pdf")
    assert not (tmp_path / "tarjado.pdf").exists()


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="Tesseract não instalado")
def test_text_over_large_blank_image_skips_ocr(tmp_path):
    # Imagem grande sem texto (timbre, fundo): o texto digital é tarjado direto e o OCR é pulado
    # (PERF-2). Imagem com texto é coberta em test_redact_ocr.py.
    source = tmp_path / "ocr.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        _image_page(page, page.rect)
        page.insert_textbox(fitz.Rect(72, 72, 400, 400), PETICAO, fontsize=10)
        doc.save(source)

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    assert result.ocr_pages == []
    assert result.image_pages == [1]
    assert CPF not in _text(result.pdf_path)


def test_large_image_is_refused_without_ocr(tmp_path, monkeypatch):
    monkeypatch.setattr("src.document_pipeline.redact.ocr_available", lambda: False)
    source = tmp_path / "ocr.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        _image_page(page, page.rect)
        page.insert_textbox(fitz.Rect(72, 72, 400, 400), PETICAO, fontsize=10)
        doc.save(source)

    with pytest.raises(RedactionUnsupportedError, match="OCR local"):
        redact_pdf(source, tmp_path / "tarjado.pdf")


def test_small_logo_is_accepted(tmp_path):
    source = tmp_path / "logo.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        _image_page(page, fitz.Rect(20, 20, 70, 70))
        page.insert_textbox(fitz.Rect(72, 100, 400, 400), PETICAO, fontsize=10)
        doc.save(source)

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    assert CPF not in _text(result.pdf_path)


def test_non_pdf_is_refused(tmp_path):
    source = tmp_path / "peticao.docx"
    source.write_bytes(b"conteudo")

    with pytest.raises(RedactionUnsupportedError, match="formato .docx"):
        redact_pdf(source, tmp_path / "tarjado.pdf")


def test_table_borders_are_preserved(tmp_path):
    source = tmp_path / "tabela.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        page.draw_rect(fitz.Rect(70, 70, 400, 90))
        page.insert_text((75, 84), f"Devedor: {NOME}  CPF {CPF}", fontsize=9)
        doc.save(source)

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    with fitz.open(result.pdf_path) as doc:
        strokes = [d for d in doc[0].get_drawings() if d["type"] == "s"]
    assert [d["rect"] for d in strokes] == [fitz.Rect(70, 70, 400, 90)]
    assert CPF not in _text(result.pdf_path)


def test_verification_reports_leaks_by_type_only(tmp_path):
    source = _pdf(tmp_path / "peticao.pdf", author="Helena Duarte Ribeiro")

    leaks, _ = verify_redaction(source, {CPF: "[CPF_001]", EMAIL: "[EMAIL_001]"})

    assert sorted(leaks) == ["CPF", "EMAIL", "METADADOS"]


def test_leak_blocks_sending_and_deletes_the_file(tmp_path, monkeypatch):
    monkeypatch.setattr("src.document_pipeline.redact._redact_pages", lambda *_: 0)
    destination = tmp_path / "tarjado.pdf"

    with pytest.raises(RedactionLeakError, match="bloqueado") as error:
        redact_pdf(_pdf(tmp_path / "peticao.pdf"), destination)

    assert not destination.exists()
    assert CPF not in str(error.value)  # a mensagem não expõe o dado


def test_engine_uploads_only_the_redacted_copy(tmp_path, monkeypatch):
    source = _pdf(tmp_path / "Processo Mariana.pdf")
    sent = {}

    def fake_convert(self, file_path):
        sent["path"] = file_path
        sent["text"] = _text(file_path)
        return "<!-- PAGE:1 -->\n\nconteúdo"

    monkeypatch.setattr(MinerUClient, "convert", fake_convert)
    events = []

    from src.document_pipeline.review import ReviewDecision

    result = MinerUEngine(
        review_callback=lambda request: ReviewDecision.approve(),
        progress_callback=lambda stage, data: events.append(stage),
    ).convert(source)

    assert sent["path"] != source
    assert "Mariana" not in sent["path"].name
    assert CPF not in sent["text"]
    assert "[CPF_001]" in sent["text"]
    assert not sent["path"].exists()  # cópia temporária apagada
    assert result.mapping[CPF] == "[CPF_001]"
    assert result.metadata["redaction"]["by_type"]["CPF"] == 1
    assert CPF not in str(result.metadata)
    assert events[:2] == ["redacting", "review"]  # revisão entre a tarja e o envio


def test_engine_does_not_call_api_when_redaction_fails(tmp_path, monkeypatch):
    monkeypatch.setattr("src.document_pipeline.redact.ocr_available", lambda: False)
    source = tmp_path / "digitalizado.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        _image_page(page, page.rect)
        doc.save(source)
    api = MagicMock()
    monkeypatch.setattr(MinerUClient, "convert", api)

    with pytest.raises(RedactionUnsupportedError):
        MinerUEngine().convert(source)

    api.assert_not_called()


def test_second_pass_continues_numbering_from_redaction():
    result = anonymize_markdown(
        "CPF [CPF_001] e outro CPF 987.654.321-00",
        mapping={CPF: "[CPF_001]"},
    )

    assert "[CPF_002]" in result.content
    assert result.placeholders[CPF] == "[CPF_001]"


def test_restore_placeholders_brings_back_original_data():
    mapping = {CPF: "[CPF_001]", "Rua das Acácias, [CEP_001]": "[ENDERECO_001]",
               "04567-120": "[CEP_001]"}

    restored = restore_placeholders("CPF [CPF_001], [ENDERECO_001] [OUTRO_009]", mapping)

    assert restored == f"CPF {CPF}, Rua das Acácias, 04567-120 [OUTRO_009]"


def test_official_pipeline_restores_original_and_keeps_anonymized(tmp_path, monkeypatch):
    engine = PipelineEngine(MagicMock(), MagicMock(), MagicMock(), MagicMock())
    source = tmp_path / "processo.pdf"
    source.touch()
    converted = DocumentResult(
        original_path=source,
        content="<!-- PAGE:1 -->\n\nCPF: [CPF_001]. Outro: 987.654.321-00",
        mapping={CPF: "[CPF_001]"},
    )
    monkeypatch.setattr(engine, "_run_conversion", lambda *_: converted)

    engine._run_official_pipeline(
        source,
        {"conversion_engine": "mineru", "exports": {"markdown": True, "anonymized": True},
         "output_path": tmp_path},
    )

    original = (tmp_path / "processo.md").read_text(encoding="utf-8")
    anonymized = (tmp_path / "processo_anon.md").read_text(encoding="utf-8")
    assert CPF in original
    assert CPF not in anonymized
    assert "[CPF_001]" in anonymized and "[CPF_002]" in anonymized
    assert "987.654.321-00" not in anonymized
