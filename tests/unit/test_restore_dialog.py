"""Janela "Restaurar resposta da IA" (etapa 6), sem abrir janela de verdade."""

import os

import pytest
import yaml

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from ui.restore_dialog import RestoreDialog  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def mapa(tmp_path):
    path = tmp_path / "peticao_mapa.yml"
    path.write_text(yaml.dump({"MARIANA SOUZA FERREIRA": "[REQUERENTE_001]", "123.456.789-09": "[CPF_001]"},
                              allow_unicode=True), encoding="utf-8")
    return path


def test_restaura_a_resposta_colada(app, mapa):
    dialog = RestoreDialog()
    dialog.set_mapping_path(mapa)
    dialog.set_answer("A [REQUERENTE_001], CPF [CPF_001], tem razão.")

    dialog.restore()

    assert dialog.output_text() == "A Mariana Souza Ferreira, CPF 123.456.789-09, tem razão."
    assert dialog.message() == ""


def test_sem_mapa_explica_o_que_fazer(app):
    dialog = RestoreDialog()
    dialog.set_answer("A [REQUERENTE_001] tem razão.")

    dialog.restore()

    assert dialog.output_text() == ""
    assert "YAML" in dialog.message()


def test_mapa_invalido_mostra_o_erro(app, tmp_path):
    errado = tmp_path / "errado.yml"
    errado.write_text("- lista\n", encoding="utf-8")
    dialog = RestoreDialog()
    dialog.set_mapping_path(errado)
    dialog.set_answer("texto")

    dialog.restore()

    assert "não parece um mapa" in dialog.message()


def test_copiar_leva_o_resultado_para_a_area_de_transferencia(app, mapa):
    dialog = RestoreDialog()
    dialog.set_mapping_path(mapa)
    dialog.set_answer("[CPF_001]")
    dialog.restore()

    dialog.copy()

    assert QApplication.clipboard().text() == "123.456.789-09"
