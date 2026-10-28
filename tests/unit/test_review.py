"""Núcleo da revisão antes do envio (etapa 5): suspeitas e tarja extra."""

from pathlib import Path

import fitz
import pytest

from src.document_pipeline.redact import redact_pdf
from src.document_pipeline.review import (
    ManualArea,
    ReviewDecision,
    build_review_request,
    find_name_candidates,
)

CPF = "123.456.789-09"  # fictício


def _pdf(path: Path, *pages: str, image_on: int | None = None) -> Path:
    with fitz.open() as doc:
        for number, text in enumerate(pages):
            page = doc.new_page()
            page.insert_textbox(fitz.Rect(72, 72, 520, 700), text, fontsize=10)
            if number == image_on:
                pixmap = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 40, 20), False)
                pixmap.set_rect(pixmap.irect, (30, 30, 30))
                page.insert_image(fitz.Rect(300, 720, 380, 760), pixmap=pixmap)  # "assinatura"
        doc.save(path)
    return path


def _text(path: Path) -> str:
    with fitz.open(path) as doc:
        return " ".join(" ".join(page.get_text() for page in doc).split())


def test_nome_raro_sem_regra_vira_suspeita_com_a_pagina():
    pages = ["Petição inicial da Requerente.", "A entrega foi acompanhada por Zenwal Montalvo Tordesi."]

    candidates = find_name_candidates(pages)

    assert [(c.text, c.pages) for c in candidates] == [("Zenwal Montalvo Tordesi", (2,))]


@pytest.mark.parametrize("texto", [
    "Comarca de São Paulo, Estado de Minas Gerais",
    "nos termos do Código Civil e do Superior Tribunal de Justiça",
    "Diante do exposto, requer a procedência.",
    "São Paulo, 15 de Outubro de 2025.",
    "Requerente: [PESSOA_001], CPF [CPF_001].",
    "conforme Porto Alegre e Belo Horizonte",
    "Parcela Vencimento Devedor CPF Valor Situação",  # cabeçalho de tabela
])
def test_termos_juridicos_lugares_e_placeholders_nao_sao_suspeitos(texto):
    assert find_name_candidates([texto]) == []


def test_suspeita_repetida_aparece_uma_vez_com_todas_as_paginas():
    pages = ["Zenwal Montalvo assinou.", "Texto.", "ZENWAL MONTALVO confirmou."]

    candidates = find_name_candidates(pages)

    assert [(c.text, c.pages) for c in candidates] == [("Zenwal Montalvo", (1, 3))]


def test_pedido_de_revisao_traz_resumo_suspeitas_e_paginas_com_imagem(tmp_path):
    source = _pdf(tmp_path / "peticao.pdf",
                  f"Requerente: MARIANA SOUZA FERREIRA, brasileira, CPF {CPF}.",
                  "Acompanhou o ato o Sr. Zenwal Montalvo Tordesi Junior, perito.",
                  image_on=1)
    redaction = redact_pdf(source, tmp_path / "tarjado.pdf")

    request = build_review_request(source, redaction)

    assert request.redacted_pdf == redaction.pdf_path
    assert request.summary["by_type"]["CPF"] == 1
    assert request.image_pages == [2]
    assert CPF not in str(request.summary)  # o resumo não leva dado


def test_nome_marcado_na_revisao_e_tarjado_e_entra_no_mapeamento(tmp_path):
    source = _pdf(tmp_path / "peticao.pdf",
                  "A entrega foi acompanhada por Zenwal Montalvo Tordesi, que assinou.")

    result = redact_pdf(source, tmp_path / "tarjado.pdf", extra_names=["Zenwal Montalvo Tordesi"])

    final = _text(result.pdf_path)
    assert "Zenwal" not in final and "Tordesi" not in final
    placeholder = result.mapping["ZENWAL MONTALVO TORDESI"]
    assert placeholder.startswith("[PESSOA_") and placeholder in final


def test_area_desenhada_some_do_pdf_inclusive_a_imagem(tmp_path):
    source = _pdf(tmp_path / "peticao.pdf", "Termos em que pede deferimento.", image_on=0)
    area = ManualArea(page=0, rect=(290, 710, 390, 770))  # sobre a "assinatura"

    result = redact_pdf(source, tmp_path / "tarjado.pdf", manual_areas=[area])

    with fitz.open(result.pdf_path) as doc:
        for image in doc[0].get_images():  # a imagem some ou fica toda em branco
            pixels = fitz.Pixmap(doc, image[0]).samples
            assert min(pixels) > 200
        assert "[OCULTO_001]" in doc[0].get_text()
    assert result.summary()["manual_areas"] == 1


def test_decisoes_prontas():
    assert ReviewDecision.approve().approved is True
    cancel = ReviewDecision.cancel()
    assert cancel.approved is False and cancel.extra_names == [] and cancel.manual_areas == []


# --- Trava no envio: o MinerU só recebe o PDF depois da revisão aprovada -------


def _engine_pdf(tmp_path):
    return _pdf(tmp_path / "peticao.pdf",
                f"Requerente: MARIANA SOUZA FERREIRA, brasileira, CPF {CPF}. "
                "A entrega foi acompanhada por Zenwal Montalvo Tordesi.")


def _capture_upload(monkeypatch):
    from src.engines.mineru_engine import MinerUClient

    sent = {}

    def fake_convert(self, file_path):
        sent["text"] = _text(file_path)
        return "<!-- PAGE:1 -->\n\nconteúdo"

    monkeypatch.setattr(MinerUClient, "convert", fake_convert)
    return sent


def test_sec_012_sem_revisao_o_motor_recusa_o_envio(tmp_path, monkeypatch):
    from src.document_pipeline.redact import RedactionError
    from src.engines.mineru_engine import MinerUEngine

    sent = _capture_upload(monkeypatch)

    with pytest.raises(RedactionError, match="revisão"):
        MinerUEngine().convert(_engine_pdf(tmp_path))
    assert sent == {}


def test_sec_012_revisao_cancelada_nao_envia_nada(tmp_path, monkeypatch):
    from src.document_pipeline.review import ReviewCancelled
    from src.engines.mineru_engine import MinerUEngine

    sent = _capture_upload(monkeypatch)

    with pytest.raises(ReviewCancelled, match="nada foi enviado"):
        MinerUEngine(review_callback=lambda request: ReviewDecision.cancel()).convert(_engine_pdf(tmp_path))
    assert sent == {}


def test_sec_012_revisao_recebe_pdf_tarjado_e_suspeitas(tmp_path, monkeypatch):
    from src.engines.mineru_engine import MinerUEngine

    _capture_upload(monkeypatch)
    seen = {}

    def review(request):
        seen["text"] = _text(request.redacted_pdf)
        seen["candidates"] = [c.text for c in request.candidates]
        return ReviewDecision.approve()

    MinerUEngine(review_callback=review).convert(_engine_pdf(tmp_path))

    assert CPF not in seen["text"]
    assert seen["candidates"] == ["Zenwal Montalvo Tordesi"]


def test_sec_012_nome_marcado_na_revisao_nao_vai_para_o_mineru(tmp_path, monkeypatch):
    from src.engines.mineru_engine import MinerUEngine

    sent = _capture_upload(monkeypatch)
    review = lambda request: ReviewDecision.approve(extra_names=["Zenwal Montalvo Tordesi"])

    result = MinerUEngine(review_callback=review).convert(_engine_pdf(tmp_path))

    assert "Zenwal" not in sent["text"] and CPF not in sent["text"]
    assert result.mapping["ZENWAL MONTALVO TORDESI"].startswith("[PESSOA_")


def test_nova_tarja_da_revisao_reaproveita_o_ocr_do_original(tmp_path, monkeypatch):
    from src.engines import mineru_engine
    from src.engines.mineru_engine import MinerUEngine

    _capture_upload(monkeypatch)
    calls = []
    original_redact = mineru_engine.redact_pdf

    def spy(*args, **kwargs):
        result = original_redact(*args, **kwargs)
        calls.append((kwargs.get("ocr_words"), result.ocr_words))
        return result

    monkeypatch.setattr(mineru_engine, "redact_pdf", spy)
    review = lambda request: ReviewDecision.approve(extra_names=["Zenwal Montalvo Tordesi"])

    MinerUEngine(review_callback=review).convert(_engine_pdf(tmp_path))

    assert len(calls) == 2
    assert calls[0][0] is None  # a primeira tarja lê o original
    assert calls[1][0] is calls[0][1]  # a segunda usa a mesma leitura
