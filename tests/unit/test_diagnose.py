"""Diagnóstico de tarja que falhou, sem expor dados pessoais."""

import json
from pathlib import Path

import fitz

from src.document_pipeline.diagnose import diagnose_pdf, mask

CPF = "123.456.789-09"
NOME = "MARIANA SOUZA FERREIRA"


def test_mascara_troca_letras_e_digitos_e_mantem_pontuacao_e_placeholders():
    assert mask("CPF nº 123.456.789-09, [PESSOA_001] Maria") == "XXX xx 999.999.999-99, [PESSOA_001] Xxxxx"


def test_relatorio_aponta_o_vazamento_sem_mostrar_o_dado(tmp_path, monkeypatch):
    source = tmp_path / "peticao.pdf"
    with fitz.open() as doc:
        doc.new_page().insert_textbox(
            fitz.Rect(72, 72, 500, 400),
            f"Requerente: {NOME}, brasileira, inscrita no CPF sob o nº {CPF}, residente.",
            fontsize=10)
        doc.save(source)
    # Simula a falha: a tarja não é aplicada, embora a busca encontre o dado.
    monkeypatch.setattr("src.document_pipeline.redact._mark_page", lambda *args: [])

    report = diagnose_pdf(source)

    printed = json.dumps(report, ensure_ascii=False)
    assert CPF not in printed and "123" not in printed and "MARIANA" not in printed
    cpf = next(leak for leak in report["leaks"] if leak["type"] == "CPF")
    assert cpf["page"] == 1
    assert "999.999.999-99" in cpf["context"]
    assert cpf["word_hits"] == 1  # a busca encontrou; o problema foi na aplicação
    assert cpf["fonts"]  # fonte do texto que sobrou (nome da fonte, tamanho, tipo)


def test_documento_sem_vazamento_tem_relatorio_vazio(tmp_path):
    source = tmp_path / "peticao.pdf"
    with fitz.open() as doc:
        doc.new_page().insert_textbox(fitz.Rect(72, 72, 500, 400),
                                      f"Requerente: {NOME}, CPF {CPF}, brasileira.", fontsize=10)
        doc.save(source)

    report = diagnose_pdf(source)

    assert report["leaks"] == []
    assert report["detected"]["CPF"] == 1
    assert Path(source).exists()
