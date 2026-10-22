"""Restauração dos dados reais na resposta da IA (etapa 6), só no computador."""

from pathlib import Path

import yaml

from src.document_pipeline.restore import load_mapping, restore_ai_answer

MAPA = {
    "MARIANA SOUZA FERREIRA": "[REQUERENTE_001]",
    "MARIANA FERREIRA": "[REQUERENTE_001]",  # forma curta: mesmo placeholder
    "JOSÉ DA SILVA ANTUNES": "[REQUERIDO_001]",
    "123.456.789-09": "[CPF_001]",
    "Camargo Distribuidora Ltda.": "[EMPRESA_001]",
}


def test_troca_placeholders_pelos_dados_e_nomes_ficam_com_iniciais_maiusculas():
    resposta = "[REQUERENTE_001] (CPF [CPF_001]) move ação contra [REQUERIDO_001] e [EMPRESA_001]."

    assert restore_ai_answer(resposta, MAPA) == (
        "Mariana Souza Ferreira (CPF 123.456.789-09) move ação contra José da Silva Antunes "
        "e Camargo Distribuidora Ltda.."
    )


def test_aceita_placeholder_reescrito_pela_ia():
    resposta = "A Requerente_001 e o REQUERIDO_1 firmaram contrato; [cpf_001] confere."

    assert restore_ai_answer(resposta, MAPA) == (
        "A Mariana Souza Ferreira e o José da Silva Antunes firmaram contrato; 123.456.789-09 confere."
    )


def test_nao_mexe_no_que_nao_esta_no_mapa():
    resposta = "Ver [PESSOA_009], SECAO_1 e art. 5º."

    assert restore_ai_answer(resposta, MAPA) == resposta


def test_pode_manter_nomes_como_estao_no_mapa():
    assert restore_ai_answer("[REQUERENTE_001]", MAPA, title_case_names=False) == "MARIANA SOUZA FERREIRA"


def test_le_o_mapa_gravado_pelo_app(tmp_path: Path):
    mapa = tmp_path / "peticao_mapa.yml"
    mapa.write_text(yaml.dump(MAPA, allow_unicode=True, sort_keys=False), encoding="utf-8")

    assert load_mapping(mapa) == MAPA


def test_mapa_invalido_da_mensagem_clara(tmp_path: Path):
    import pytest

    mapa = tmp_path / "errado.yml"
    mapa.write_text("- uma lista\n- não é mapa\n", encoding="utf-8")

    with pytest.raises(ValueError, match="não parece um mapa do EraserID"):
        load_mapping(mapa)
