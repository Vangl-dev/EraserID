"""Tela de revisão antes do envio (etapa 5), sem abrir janela de verdade."""

import os
from pathlib import Path

import fitz
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRect, Qt, QThread  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog  # noqa: E402

from src.document_pipeline.review import NameCandidate, ReviewDecision, ReviewRequest  # noqa: E402
from ui.review_dialog import ReviewBridge, ReviewDialog  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def request_(tmp_path):
    pdf = tmp_path / "tarjado.pdf"
    with fitz.open() as doc:
        for number in range(3):
            doc.new_page().insert_text((72, 72), f"Página {number + 1}: [PESSOA_001] e texto.")
        doc.save(pdf)
    return ReviewRequest(
        source=tmp_path / "peticao.pdf", redacted_pdf=pdf,
        summary={"by_type": {"CPF": 2, "PESSOA": 3}, "pages": 3},
        candidates=[NameCandidate("Zenwal Montalvo Tordesi", (2,)), NameCandidate("Fazenda Boa Vista", (3,))],
        image_pages=[3],
    )


def test_mostra_resumo_suspeitas_e_paginas_com_imagem(app, request_):
    dialog = ReviewDialog(request_)

    assert "2 CPF" in dialog.summary_text() and "3 PESSOA" in dialog.summary_text()
    assert dialog.candidate_texts() == ["Zenwal Montalvo Tordesi (pág. 2)", "Fazenda Boa Vista (pág. 3)"]
    assert "3" in dialog.images_text()
    assert dialog.page_label() == "Página 1 de 3"


def test_aprovar_sem_marcar_nada(app, request_):
    dialog = ReviewDialog(request_)

    dialog.approve()

    assert dialog.result() == QDialog.Accepted
    assert dialog.decision() == ReviewDecision.approve()


def test_suspeita_marcada_vai_para_a_tarja(app, request_):
    dialog = ReviewDialog(request_)

    dialog.set_candidate_checked(0, True)
    dialog.approve()

    assert dialog.decision().extra_names == ["Zenwal Montalvo Tordesi"]


def test_area_desenhada_vira_coordenada_do_pdf(app, request_):
    dialog = ReviewDialog(request_)
    dialog.go_to_page(1)  # índice começa em 0: segunda página
    zoom = dialog.zoom()

    dialog.add_area(QRect(int(100 * zoom), int(200 * zoom), int(80 * zoom), int(40 * zoom)))
    dialog.approve()

    (area,) = dialog.decision().manual_areas
    assert area.page == 1
    assert area.rect == pytest.approx((100, 200, 180, 240), abs=1.5)


def test_desfazer_remove_a_ultima_area(app, request_):
    dialog = ReviewDialog(request_)
    dialog.add_area(QRect(10, 10, 50, 50))
    dialog.add_area(QRect(70, 70, 50, 50))

    dialog.undo_area()
    dialog.approve()

    assert len(dialog.decision().manual_areas) == 1


def test_cancelar_nao_envia(app, request_):
    dialog = ReviewDialog(request_)
    dialog.set_candidate_checked(0, True)

    dialog.reject()

    assert dialog.decision() == ReviewDecision.cancel()


def test_navegacao_entre_paginas(app, request_):
    dialog = ReviewDialog(request_)

    dialog.next_page()
    dialog.next_page()
    dialog.next_page()  # não passa da última

    assert dialog.page_label() == "Página 3 de 3"
    dialog.previous_page()
    assert dialog.page_label() == "Página 2 de 3"


def test_ponte_entrega_a_decisao_ao_processamento_em_outra_thread(app, request_, monkeypatch):
    """O processamento roda numa QThread; a tela abre na thread da interface."""
    monkeypatch.setattr(ReviewDialog, "exec",
                        lambda self: (self.set_candidate_checked(0, True), self.approve(),
                                      QDialog.Accepted)[-1])
    bridge = ReviewBridge()
    results = []

    class Worker(QThread):
        def run(self):
            results.append(bridge.callback(request_))

    worker = Worker()
    worker.start()
    while not worker.isFinished():
        app.processEvents()
    worker.wait()

    assert results == [ReviewDecision.approve(extra_names=["Zenwal Montalvo Tordesi"])]


def test_ponte_na_propria_thread_da_interface_nao_trava(app, request_, monkeypatch):
    monkeypatch.setattr(ReviewDialog, "exec", lambda self: (self.reject(), QDialog.Rejected)[-1])

    assert ReviewBridge().callback(request_) == ReviewDecision.cancel()


def test_caminho_da_janela_principal_revisa_antes_de_enviar(app, tmp_path, monkeypatch):
    """WorkerArquivo (QThread) + pipeline real + ponte: o nome marcado não vai ao MinerU."""
    from src.bootstrap import create_services
    from src.engines.mineru_engine import MinerUClient
    from ui.workers import WorkerArquivo

    sent = {}

    def fake_convert(self, file_path):
        with fitz.open(file_path) as doc:
            sent["text"] = " ".join(page.get_text() for page in doc)
        return "<!-- PAGE:1 -->\n\n" + sent["text"] * 20  # devolve o que recebeu

    monkeypatch.setattr(MinerUClient, "convert", fake_convert)
    monkeypatch.setattr(ReviewDialog, "exec",
                        lambda self: (self.set_candidate_checked(0, True), self.approve(),
                                      QDialog.Accepted)[-1])
    source = tmp_path / "peticao.pdf"
    with fitz.open() as doc:
        doc.new_page().insert_textbox(
            fitz.Rect(72, 72, 520, 400),
            "Requerente: MARIANA SOUZA FERREIRA, brasileira, CPF 123.456.789-09. "
            "A entrega foi acompanhada por Zenwal Montalvo Tordesi.", fontsize=10)
        doc.save(source)

    bridge = ReviewBridge()
    worker = WorkerArquivo(create_services(), str(source), {
        "workflow": "anonymization", "conversion_engine": "mineru", "output_path": tmp_path,
        "exports": {"markdown": True, "anonymized": True}, "review_callback": bridge.callback,
    })
    errors = []
    worker.erro.connect(errors.append)
    worker.start()
    while not worker.isFinished():
        app.processEvents()
    worker.wait()
    app.processEvents()

    assert errors == []
    assert "Zenwal" not in sent["text"] and "123.456.789-09" not in sent["text"]


def test_avisa_quais_paginas_foram_lidas_por_ocr(app, request_):
    request_.ocr_pages = [1, 3]

    text = ReviewDialog(request_).images_text()

    assert "lidas por OCR: 1, 3" in text and "confira" in text


def test_revisao_de_docx_mostra_o_texto_no_lugar_das_paginas(app, tmp_path):
    request = ReviewRequest(
        source=tmp_path / "peticao.docx", redacted_pdf=None,
        summary={"by_type": {"CPF": 1}, "images_removed": 2},
        candidates=[NameCandidate("Zenwal Montalvo Tordesi", ())], image_pages=[],
        text_preview="Requerente: [REQUERENTE_001], CPF [CPF_001].",
    )
    dialog = ReviewDialog(request)

    assert "Requerente: [REQUERENTE_001]" in dialog.preview_text()
    assert dialog.candidate_texts() == ["Zenwal Montalvo Tordesi"]
    assert "2 imagens removidas" in dialog.images_text()
    dialog.set_candidate_checked(0, True)
    dialog.approve()
    assert dialog.decision().extra_names == ["Zenwal Montalvo Tordesi"]


def test_janela_principal_leva_a_opcao_de_docx_ao_pipeline(app, tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    from ui.main_window import MainWindow

    captured = {}

    class FakeWorker:
        def __init__(self, service, arquivo, config):
            captured.update(config)
            self.resultado = self.progresso = self.erro = self.finished = MagicMock()

        def start(self):
            pass

    monkeypatch.setattr("ui.workers.WorkerArquivo", FakeWorker)
    source = tmp_path / "peticao.docx"
    source.write_bytes(b"x")
    window = MainWindow(MagicMock())
    window._current_file = source

    window._chk_mineru_docs.setChecked(False)
    window._start_processing()
    assert captured["mineru_documents"] is False

    window._chk_mineru_docs.setChecked(True)
    window._start_processing()
    assert captured["mineru_documents"] is True


def test_botoes_da_conclusao_refletem_os_arquivos_gerados(app, tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    from PySide6.QtGui import QDesktopServices

    from ui.main_window import MainWindow

    opened = []
    monkeypatch.setattr(QDesktopServices, "openUrl", lambda url: opened.append(url.toLocalFile()) or True)
    md = tmp_path / "peticao.md"
    md.write_text("# Petição", encoding="utf-8")
    window = MainWindow(MagicMock())
    window._start_time = 0

    window._on_result({"markdown": str(md), "output_dir": str(tmp_path)})  # sem _anon.md

    assert window._open_md_btn.isEnabled()
    assert not window._open_anon_btn.isEnabled()
    assert "anonimizado" in window._open_anon_btn.toolTip()
    window._open_output_folder()
    window._open_markdown()
    assert opened == [str(tmp_path), str(md)]
