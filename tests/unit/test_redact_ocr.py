"""Tarja de PDF digitalizado com OCR local (etapa 7)."""

import shutil
from pathlib import Path

import fitz
import pytest

from src.document_pipeline import redact
from src.document_pipeline.redact import (
    RedactionUnsupportedError,
    fix_ocr_emails,
    fold_for_search,
    pages_needing_ocr,
    redact_pdf,
)

needs_tesseract = pytest.mark.skipif(shutil.which("tesseract") is None,
                                     reason="Tesseract não instalado")


def _scanned_from(digital: Path, destination: Path, pages=None, dpi=200) -> Path:
    """Simula a digitalização: cada página vira só imagem, sem texto."""
    with fitz.open(digital) as source, fitz.open() as scan:
        for page in source:
            if pages is not None and page.number not in pages:
                continue
            new = scan.new_page(width=page.rect.width, height=page.rect.height)
            new.insert_image(new.rect, pixmap=page.get_pixmap(dpi=dpi))
        scan.save(destination)
    return destination


def _ocr_text(path: Path) -> str:
    """Leitura independente da usada na tarja: Tesseract em modo de bloco único (psm 6)."""
    import subprocess

    texts = []
    with fitz.open(path) as doc:
        for page in doc:
            image = page.get_pixmap(dpi=200).tobytes("png")
            texts.append(subprocess.run(["tesseract", "stdin", "stdout", "-l", "por", "--psm", "6"],
                                        input=image, capture_output=True, check=True).stdout.decode())
    return " ".join(" ".join(texts).split())


@pytest.mark.parametrize("ruido, limpo", [
    ("“Matos", "matos"), ("Matos”", "matos"), ("|Ferreira", "ferreira"), ("'Souza'", "souza"),
    ("—“Matos", "matos"), ("–Lima", "lima"),
])
def test_busca_ignora_ruido_comum_do_ocr(ruido, limpo):
    assert fold_for_search(ruido) == limpo


def test_arroba_lida_como_q_ou_e_comercial_e_equivalente():
    real = fold_for_search("mariana.ferreira@exemplo.com.br")
    for lido in ("mariana.ferreiraQexemplo.com.br", "mariana.ferreira&exemplo.com.br",
                 "mariana.ferreira©exemplo.com.br", "mariana.ferreiraQ&Qexemplo.com.br"):
        assert fold_for_search(lido) == real


@pytest.mark.parametrize("lido", ["mariana.ferreiraQexemplo.com.br", "joao.silva&empresa.com",
                                  "contato©escritorio.adv.br"])
def test_email_com_arroba_mal_lida_e_reconhecido(lido):
    assert "@" in fix_ocr_emails(f"e-mail {lido}, telefone")


def test_ocr_2_arroba_lida_como_varios_sinais_vira_uma_so():
    assert fix_ocr_emails("mariana.ferreiraQ&Qexemplo.com.br") == "mariana.ferreira@exemplo.com.br"


@pytest.mark.parametrize("texto", ["Quinta Turma", "Qualificação das partes", "S&P Global", "www.tjsp.jus.br"])
def test_correcao_de_email_nao_mexe_em_texto_comum(texto):
    assert fix_ocr_emails(texto) == texto


def test_identifica_paginas_que_precisam_de_ocr(tmp_path):
    digital = tmp_path / "digital.pdf"
    with fitz.open() as doc:
        doc.new_page().insert_textbox(fitz.Rect(72, 72, 500, 500), "Texto digital da petição. " * 5)
        doc.save(digital)
    scanned = _scanned_from(digital, tmp_path / "scan.pdf")

    with fitz.open(digital) as doc:
        assert pages_needing_ocr(doc) == []
    with fitz.open(scanned) as doc:
        assert pages_needing_ocr(doc) == [0]


def test_sem_tesseract_o_digitalizado_continua_recusado(tmp_path, monkeypatch):
    monkeypatch.setattr(redact, "ocr_available", lambda: False)
    digital = tmp_path / "digital.pdf"
    with fitz.open() as doc:
        doc.new_page().insert_textbox(fitz.Rect(72, 72, 500, 500), "Texto digital da petição. " * 5)
        doc.save(digital)

    with pytest.raises(RedactionUnsupportedError, match="Tesseract"):
        redact_pdf(_scanned_from(digital, tmp_path / "scan.pdf"), tmp_path / "tarjado.pdf")


@needs_tesseract
def test_digitalizado_e_tarjado_na_imagem_e_conferido_por_ocr(tmp_path):
    """OCR-1: a primeira leitura pulava a tabela (página 2) e a conferência barrava o envio."""
    from tests.fixtures.peticao_ficticia import build

    scanned = _scanned_from(build(tmp_path / "digital.pdf"), tmp_path / "scan.pdf")
    progress = []

    result = redact_pdf(scanned, tmp_path / "tarjado.pdf",
                        progress=lambda stage, data: progress.append((stage, data)))

    final = _ocr_text(result.pdf_path).casefold()
    for dado in ("MARIANA SOUZA FERREIRA", "ROBERTO ALVES CAMARGO", "Helena Duarte Ribeiro",
                 "Matos", "123.456.789-09", "987.654.321-00", "mariana.ferreira", "roberto.camargo",
                 "98765-4321", "Rua das Acácias", "04567-120"):
        assert dado.casefold() not in final, dado
    assert "contrato de fornecimento" in final  # conteúdo jurídico continua legível
    assert result.ocr_pages == [1, 2]
    assert ("ocr", {"current": 2, "total": 2}) in progress
    assert ("ocr_check", {"current": 2, "total": 2}) in progress


@needs_tesseract
def test_ocr_reaproveitado_nao_le_o_original_de_novo_mas_confere_o_final(tmp_path, monkeypatch):
    from tests.fixtures.peticao_ficticia import build

    scanned = _scanned_from(build(tmp_path / "digital.pdf"), tmp_path / "scan.pdf")
    first = redact_pdf(scanned, tmp_path / "primeira.pdf")
    stages = []
    real_read = redact.read_pages

    def counting_read(pages, progress=None, stage="ocr", **kwargs):
        stages.append(stage)
        return real_read(pages, progress, stage, **kwargs)

    monkeypatch.setattr(redact, "read_pages", counting_read)

    second = redact_pdf(scanned, tmp_path / "segunda.pdf", extra_names=["Contrato Fornecimento"],
                        ocr_words=first.ocr_words)

    assert stages == ["ocr_check"]  # só a conferência do arquivo final lê por OCR
    assert second.ocr_pages == first.ocr_pages
    final = _ocr_text(second.pdf_path).casefold()
    for dado in ("MARIANA SOUZA FERREIRA", "123.456.789-09", "Rua das Acácias"):
        assert dado.casefold() not in final, dado
