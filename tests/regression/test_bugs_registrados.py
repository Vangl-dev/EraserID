"""Regras de não regressão dos bugs registrados em docs/BUGS.md.

Cada teste leva o ID do bug no nome. Bugs abertos usam ``xfail(strict=True)``:
o teste passa enquanto o bug existe e FALHA quando ele for corrigido. Ao
corrigir, remova o marcador ``xfail`` e atualize o status em docs/BUGS.md.
"""

import io
import shutil
import re
from pathlib import Path
from unittest.mock import MagicMock, patch

import fitz
import pytest
import requests

from src.document_pipeline.anonymize import anonymize_markdown, restore_placeholders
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


@pytest.mark.parametrize("texto", [
    "Advogada OAB/SP 123.456",
    "Dra. Fulana, OAB/SP nº 123.456, advogada",
    "inscrita na OAB/SP sob o nº 123.456",
    "OAB nº 123.456/SP",
    "OAB-SP 123456",
    "OAB/SP, sob o n. 123.456",
])
def test_anon_001_numero_da_oab_e_anonimizado(texto):
    content = anonymize_markdown(texto).content
    assert "123.456" not in content and "123456" not in content
    assert "[OAB_001]" in content


@pytest.mark.parametrize("texto, numero, prefixo", [
    ("veículo de placa ABC-1D23, cor prata", "ABC-1D23", "PLACA"),
    ("placa nº ABC1234", "ABC1234", "PLACA"),
    ("PIS/PASEP 123.45678.90-1", "123.45678.90-1", "PIS"),
    ("NIT: 12345678901", "12345678901", "PIS"),
    ("CNH nº 01234567890", "01234567890", "CNH"),
])
def test_anon_001_documentos_com_rotulo_sao_anonimizados(texto, numero, prefixo):
    content = anonymize_markdown(texto).content
    assert numero not in content
    assert f"[{prefixo}_001]" in content


@pytest.mark.parametrize("texto", [
    "condenação ao pagamento de R$ 123.456,00",
    "nos termos do CPC-2015 e do art. 1.234 do Código Civil",
    "prerrogativa da OAB, conforme art. 133 da Constituição",
])
def test_anon_001_valores_e_normas_nao_viram_documento(texto):
    assert anonymize_markdown(texto).content == texto


@pytest.mark.parametrize("texto, nome", [
    (f"MARIA SILVA, brasileira, casada, CPF {CPF}", "MARIA SILVA"),
    ("Ana Carolina Santos, brasileira, solteira, empresária", "Ana Carolina Santos"),
    ("JOÃO PEREIRA, portador do RG 12.345.678-9", "JOÃO PEREIRA"),
    ("Carlos Eduardo Lima, inscrito no CPF sob o nº", "Carlos Eduardo Lima"),
    ("Beatriz Nogueira Prado, viúva, aposentada", "Beatriz Nogueira Prado"),
])
def test_anon_003_nome_na_qualificacao_das_partes_e_anonimizado(texto, nome):
    content = anonymize_markdown(texto).content
    assert nome not in content
    assert "[PESSOA_001]" in content


@pytest.mark.parametrize("texto, nome", [
    ("a entrega foi presenciada por Paulo Henrique Matos, que confirmou", "Paulo Henrique Matos"),
    ("conforme relatou Fernanda Oliveira em depoimento", "Fernanda Oliveira"),
    ("assinado por Antônio Carlos de Souza", "Antônio Carlos de Souza"),
])
def test_anon_003_nome_com_prenome_conhecido_e_anonimizado_sem_rotulo(texto, nome):
    content = anonymize_markdown(texto).content
    assert nome not in content
    assert "[PESSOA_001]" in content


@pytest.mark.parametrize("texto", [
    "aplica-se a Lei Maria da Penha (Lei nº 11.340/2006)",
    "Comarca de São Paulo e de Santa Maria",
    "pesquisa da Fundação Getúlio Vargas",
    "pagamento ao Banco do Brasil S.A.",
    "Tribunal de Justiça do Estado de São Paulo",
    "Hospital São José, Escola Dom Pedro",
])
def test_anon_003_nomes_de_instituicoes_e_leis_nao_viram_pessoa(texto):
    assert anonymize_markdown(texto).content == texto


def test_anon_003_nome_detectado_e_substituido_em_todas_as_ocorrencias():
    texto = (
        "Requerente: Mariana Souza Ferreira, brasileira, casada. "
        "Notificada, a Sra. Ferreira compareceu. Mariana Ferreira assinou o termo. "
        "Recibo em nome de MARIANA SOUZA FERREIRA."
    )
    result = anonymize_markdown(texto)

    assert "Ferreira" not in result.content and "FERREIRA" not in result.content
    assert "Mariana" not in result.content
    assert result.content.count("[REQUERENTE_001]") == 4  # etapa 6: o papel vem do rótulo
    assert "[PESSOA_" not in result.content


def test_anon_007_empresa_com_nome_de_pessoa_do_documento_e_anonimizada():
    texto = (
        "Requerido: Roberto Alves Camargo, brasileiro, sócio da Camargo Distribuidora Ltda., "
        "com conta no Banco do Brasil S.A."
    )
    content = anonymize_markdown(texto).content

    assert "Camargo" not in content
    assert "[EMPRESA_001]" in content
    assert "Banco do Brasil S.A." in content  # sem nome de pessoa: preservada


def test_anon_003_restauracao_devolve_o_nome_completo():
    texto = "Requerente: Mariana Souza Ferreira, brasileira. A Sra. Ferreira compareceu."
    result = anonymize_markdown(texto)

    restored = restore_placeholders(result.content, result.placeholders)
    assert restored.count("MARIANA SOUZA FERREIRA") == 2


@pytest.mark.parametrize("texto", [
    "O autor pede tutela urgente.",
    "a mãe recebeu pensão por morte",
    "a Requerente celebrou com o Requerido contrato de fornecimento de mercadorias",
    "O Requerido deixou de pagar as parcelas descritas na tabela abaixo",
])
def test_obs_4_rotulo_processual_nao_marca_frase_comum_como_pessoa(texto):
    assert anonymize_markdown(texto).content == texto


@pytest.mark.parametrize("texto, nome", [
    ("Requerente: MARIANA SOUZA FERREIRA, brasileira", "MARIANA SOUZA FERREIRA"),
    ("Requerido: José da Silva Antunes, brasileiro", "José da Silva Antunes"),
    ("requerido JOSÉ DA SILVA, brasileiro", "JOSÉ DA SILVA"),
    ("filho de mãe Maria Aparecida Souza", "Maria Aparecida Souza"),
    ("assistido pela Dra. Helena Duarte Ribeiro", "Helena Duarte Ribeiro"),
])
def test_obs_4_nomes_apos_rotulo_continuam_anonimizados(texto, nome):
    content = anonymize_markdown(texto).content
    assert nome not in content
    assert re.search(r"\[(PESSOA|REQUERENTE|REQUERIDO|ADVOGADO)_001\]", content)  # etapa 6: papel


def test_obs_3_validacao_encontra_cpf_em_linha_que_comeca_com_placeholder():
    assert validate_markdown(f"[PESSOA_001], CPF {CPF}").valid is False


def test_obs_1_relatorio_de_validacao_nao_contem_o_dado_pessoal(tmp_path):
    report = tmp_path / "validation.json"
    result = validate_markdown(f"Texto com CPF {CPF} esquecido.\nAdvogada OAB/SP 123.456")
    save_validation_report(result, report)

    saved = report.read_text(encoding="utf-8")
    assert CPF not in saved and "123.456" not in saved
    assert result.sensitive_data == ["cpf (linha 1)", "oab (linha 2)"]  # tipo e linha, sem o valor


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


def test_obs_5_markdown_utf8_nao_e_lido_como_latin1():
    # Para text/* sem charset, o requests presume ISO-8859-1 e estragaria os acentos.
    response = requests.models.Response()
    response.status_code = 200
    response.raw = io.BytesIO("Ação de Cobrança".encode("utf-8"))
    response.headers["Content-Type"] = "text/markdown"
    response.encoding = "ISO-8859-1"
    client = MinerUClient.__new__(MinerUClient)
    client._progress = None
    client._timeout = 5

    with patch("src.engines.mineru_engine.requests.get", return_value=response):
        assert client._download("https://cdn.mineru.net/full.md") == "Ação de Cobrança"


def test_registro_lista_todos_os_ids_testados_aqui():
    """Todo ID usado nesta suíte precisa existir em docs/BUGS.md."""
    registry = (Path(__file__).parents[2] / "docs" / "BUGS.md").read_text(encoding="utf-8")
    for bug_id in ("SEC-003", "SEC-004", "SEC-007", "ANON-001", "ANON-003",
                   "OBS-1", "OBS-3", "OBS-4", "OBS-5", "OBS-7", "ANON-004", "ANON-002", "ANON-007", "PERF-1", "REAL-1", "MD-4", "ANON-009", "ANON-010", "ANON-011", "MD-3", "BUG-014", "BUG-015", "PERF-2", "OBS-2", "BUG-011", "SEC-010", "MD-1", "BUG-012", "MD-2", "BUG-013", "SEC-011", "SEC-012", "OCR-1", "OCR-2"):
        assert f"**{bug_id}**" in registry, bug_id


def test_anon_001_oab_e_tarjada_no_pdf_enviado(tmp_path):
    source = _pdf(tmp_path / "assinatura.pdf",
                  "Termos em que pede deferimento. Dra. Helena Duarte Ribeiro, OAB/SP nº 123.456")

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    final = _text(result.pdf_path)
    assert "123.456" not in final
    assert "[OAB_001]" in final


@pytest.mark.parametrize("texto, vestigios", [
    ("residente na Rua das Flores, n. 123, Jardim América, São Paulo/SP", ["Flores", "123", "América"]),
    ("domiciliado na Av. Paulista, 1.578, conjunto 12, Bela Vista", ["Paulista", "578", "conjunto 12", "Bela Vista"]),
    ("com sede na Rua 7 de Setembro, 100, Centro", ["Setembro", "100"]),
    ("residente na Rua Dr. Arnaldo, 455", ["Arnaldo", "455"]),
    ("residente à Alameda Santos, s/n, Jardins", ["Santos", "Jardins"]),
    ("residente na Estrada do Campo Limpo, km 12, casa 3", ["Campo Limpo", "km 12", "casa 3"]),
    ("residente na R. Augusta, 2.000, sala 5", ["Augusta", "2.000", "sala 5"]),
    ("residente na Rua das Flores, nº 123, apto. 45, Bairro Centro", ["Flores", "apto. 45", "Bairro Centro"]),
])
def test_anon_004_enderecos_comuns_sao_anonimizados_por_inteiro(texto, vestigios):
    content = anonymize_markdown(texto).content
    assert "[ENDERECO_001]" in content
    for vestigio in vestigios:
        assert vestigio not in content, vestigio


@pytest.mark.parametrize("texto", [
    "a rua principal tem 2 faixas",
    "a avenida de acesso fica a 3 km",
    "Rua sem saída, conforme art. 5º",
])
def test_anon_004_frase_comum_com_logradouro_nao_vira_endereco(texto):
    assert anonymize_markdown(texto).content == texto


# --- Ponta a ponta: petição fictícia completa --------------------------------


def test_peticao_ficticia_tarjada_sem_vazamento_e_sem_apagar_conteudo_juridico(tmp_path):
    """SEC-001, SEC-007, ANON-001, ANON-004, OBS-4 num documento inteiro."""
    from tests.fixtures.peticao_ficticia import GABARITO, PRESERVAR, build

    result = redact_pdf(build(tmp_path / "peticao.pdf"), tmp_path / "tarjado.pdf")

    final = " ".join(_text(result.pdf_path).split()).casefold()
    for dado in GABARITO:
        # O valor inteiro e cada trecho numérico isolado (ex.: "123.456" da OAB).
        for parte in [dado, *re.findall(r"\d[\d./-]{3,}\d", dado)]:
            assert parte.casefold() not in final, parte
    for trecho in PRESERVAR:
        assert trecho.casefold() in final, trecho
    with fitz.open(result.pdf_path) as doc:
        assert not doc.metadata["author"] and not doc.metadata["title"]


@pytest.mark.parametrize("titulo", [
    "EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO",
    "V. DEMONSTRATIVO DO DÉBITO",
    "AÇÃO DE COBRANÇA C/C INDENIZAÇÃO POR DANOS MORAIS",
    "RECLAMAÇÃO TRABALHISTA COM PEDIDO DE TUTELA DE URGÊNCIA",
    "CONTRATO DE PRESTAÇÃO DE SERVIÇOS",
    "PROCURAÇÃO AD JUDICIA ET EXTRA",
])
def test_obs_7_titulos_juridicos_em_maiusculas_nao_viram_pessoa(titulo):
    assert anonymize_markdown(titulo).content == titulo


@pytest.mark.parametrize("texto, nome", [
    ("MARIANA SOUZA FERREIRA, brasileira, casada", "MARIANA SOUZA FERREIRA"),
    ("assinado por MARIA DAS DORES SANTOS em 10/03/2024", "MARIA DAS DORES SANTOS"),
])
def test_obs_7_nomes_em_maiusculas_continuam_anonimizados(texto, nome):
    assert nome not in anonymize_markdown(texto).content


@pytest.mark.parametrize("texto", [
    "Processo nº 1012345-67.2025.8.26.0100",
    "nos autos do processo 0001234-56.2024.5.02.0609, em trâmite",
])
def test_anon_002_numero_do_processo_e_preservado(texto):
    """DECISION-016: número de processo não é dado pessoal e fica no texto."""
    assert anonymize_markdown(texto).content == texto


def test_perf_1_anonimizar_processo_longo_nao_e_quadratico(tmp_path):
    """PERF-1: olhar o texto inteiro antes de cada nome deixava 300 páginas em ~36 s."""
    import time

    from tests.fixtures.peticao_ficticia import build

    with fitz.open(build(tmp_path / "peticao.pdf")) as doc:
        texto = " ".join(page.get_text() for page in doc) * 150  # ~300 páginas

    inicio = time.perf_counter()
    anonymize_markdown(texto)
    assert time.perf_counter() - inicio < 30  # folga larga: o defeito levava ~36 s aqui


# --- Etapa 4: opções da interface e modo "Gerar Markdown" ---------------------


def _run_official(tmp_path, monkeypatch, **config):
    from src.core.models.document import DocumentResult
    from src.services.pipeline_engine import PipelineEngine

    engine = PipelineEngine(MagicMock(), MagicMock(), MagicMock(), MagicMock())
    source = tmp_path / "processo.pdf"
    source.touch()
    converted = DocumentResult(
        original_path=source,
        content="<!-- PAGE:1 -->\n\nRequerente: [PESSOA_001], CPF [CPF_001].",
        mapping={"MARIANA SOUZA FERREIRA": "[PESSOA_001]", CPF: "[CPF_001]"},
    )
    monkeypatch.setattr(engine, "_run_conversion", lambda *_: converted)
    exports = {"markdown": True, "anonymized": True, **config.pop("exports", {})}
    return engine._run_official_pipeline(
        source, {"conversion_engine": "mineru", "exports": exports, "output_path": tmp_path, **config})


def test_obs_2_yaml_e_gerado_so_quando_pedido(tmp_path, monkeypatch):
    _run_official(tmp_path, monkeypatch, exports={"yaml": False})
    assert not (tmp_path / "processo_mapa.yml").exists()

    result = _run_official(tmp_path, monkeypatch, exports={"yaml": True})
    mapa = tmp_path / "processo_mapa.yml"
    assert mapa.exists() and CPF in mapa.read_text(encoding="utf-8")
    assert result.metadata["yaml_file"] == str(mapa)


def test_obs_2_validacao_so_e_gravada_com_diagnosticos(tmp_path, monkeypatch):
    result = _run_official(tmp_path, monkeypatch, diagnostics=False)
    assert not (tmp_path / "processo_validation.json").exists()
    assert "valid" in result.metadata["validation"]  # a validação roda mesmo assim

    _run_official(tmp_path, monkeypatch, diagnostics=True)
    assert (tmp_path / "processo_validation.json").exists()


def test_bug_011_janela_encontra_o_yaml_gerado(tmp_path, monkeypatch):
    from ui.workers import WorkerArquivo

    result = _run_official(tmp_path, monkeypatch, exports={"yaml": True})
    worker = WorkerArquivo.__new__(WorkerArquivo)
    worker._config = {"exports": {"markdown": True, "anonymized": True, "yaml": True},
                      "output_path": tmp_path}

    assert worker._to_dict(result)["yaml"] == str(tmp_path / "processo_mapa.yml")


def test_sec_010_modo_markdown_usa_o_pipeline_sem_gravar_anonimizado(tmp_path):
    from cli import run

    source = tmp_path / "contrato.docx"
    source.write_bytes(b"docx")
    service = MagicMock()

    with patch("src.bootstrap.create_services", return_value=service):
        assert run(["--markdown", str(source)]) == 0

    file_path, _, config = service.process_file.call_args.args
    assert file_path == source
    assert config["exports"] == {"markdown": True, "anonymized": False}


def test_sec_010_formato_que_nao_e_pdf_nao_chama_o_mineru(tmp_path, monkeypatch):
    from src.bootstrap import create_services

    monkeypatch.setattr(MinerUClient, "convert", MagicMock(side_effect=AssertionError("enviou")))
    source = tmp_path / "peticao.txt"
    source.write_text(f"Requerente: Mariana Souza Ferreira, brasileira, CPF {CPF}.\n" * 30,
                      encoding="utf-8")

    create_services().process_file(source, "anonymization", {
        "conversion_engine": "mineru", "output_path": tmp_path,
        "exports": {"markdown": True, "anonymized": True},
    })

    anon = (tmp_path / "peticao_anon.md").read_text(encoding="utf-8")
    assert CPF not in anon and "Mariana" not in anon


def test_bug_012_docx_e_convertido_localmente_e_anonimizado(tmp_path, monkeypatch):
    """O complemento [docx] do MarkItDown faltava: todo DOCX falhava ao converter."""
    docx = pytest.importorskip("docx")  # python-docx, só para montar o arquivo de teste
    from src.bootstrap import create_services

    monkeypatch.setattr(MinerUClient, "convert", MagicMock(side_effect=AssertionError("enviou")))
    document = docx.Document()
    document.add_paragraph(f"Requerente: MARIANA SOUZA FERREIRA, brasileira, CPF {CPF}.")
    table = document.add_table(rows=2, cols=2)
    for (row, col), value in {(0, 0): "Devedor", (0, 1): "CPF",
                              (1, 0): "ROBERTO ALVES CAMARGO", (1, 1): "987.654.321-00"}.items():
        table.cell(row, col).text = value
    source = tmp_path / "peticao.docx"
    document.save(source)

    create_services().process_file(source, "anonymization", {
        "conversion_engine": "mineru", "output_path": tmp_path,
        "exports": {"markdown": True, "anonymized": True},
    })

    anon = (tmp_path / "peticao_anon.md").read_text(encoding="utf-8")
    for dado in (CPF, "987.654.321-00", "MARIANA", "CAMARGO"):
        assert dado not in anon
    assert "| Devedor | CPF |" in anon  # tabela com cabeçalho de verdade (MD-2)


@pytest.mark.parametrize("nome", ["planilha.numbers", "documento.wpd", "arquivo.xyz"])
def test_bug_013_formato_sem_conversor_da_mensagem_clara(tmp_path, nome):
    from src.bootstrap import create_services

    source = tmp_path / nome
    source.write_bytes(b"conteudo")

    with pytest.raises(ValueError, match=r"^Formato não suportado: \.\w+\. Salve o documento como PDF ou DOCX"):
        create_services().process_file(source, "anonymization", {
            "conversion_engine": "mineru", "output_path": tmp_path,
            "exports": {"markdown": True, "anonymized": True},
        })


# --- Etapa 6: placeholders com o papel da pessoa -----------------------------


def test_papel_processual_vira_o_nome_do_placeholder():
    texto = (
        "Requerente: MARIANA SOUZA FERREIRA, brasileira. Requerido: ROBERTO ALVES CAMARGO, "
        "brasileiro. Testemunha: Paulo Henrique Matos. Beatriz Nogueira Prado, viúva, "
        "compareceu. Assina a Dra. Helena Duarte Ribeiro, OAB/SP 123.456."
    )
    content = anonymize_markdown(texto).content

    assert "Requerente: [REQUERENTE_001]" in content
    assert "Requerido: [REQUERIDO_001]" in content
    assert "Testemunha: [TESTEMUNHA_001]" in content
    assert "Dra. [ADVOGADO_001], [OAB_001]" in content
    assert "[PESSOA_001], viúva" in content  # sem papel conhecido


def test_papel_se_mantem_em_todas_as_ocorrencias_e_formas_curtas():
    texto = ("Autora: Mariana Souza Ferreira, brasileira. A Sra. Ferreira compareceu. "
             "Mariana Ferreira assinou. MARIANA SOUZA FERREIRA recebeu.")
    content = anonymize_markdown(texto).content

    assert content.count("[AUTOR_001]") == 4
    assert "PESSOA" not in content


def test_duas_pessoas_com_o_mesmo_papel_recebem_numeros_diferentes():
    texto = "Requerente: Mariana Souza Ferreira. Requerente: Carlos Eduardo Lima."
    content = anonymize_markdown(texto).content

    assert "[REQUERENTE_001]" in content and "[REQUERENTE_002]" in content


@pytest.mark.parametrize("rotulo, papel", [
    ("Reclamante", "RECLAMANTE"), ("Reclamada", "RECLAMADO"), ("Ré", "REU"), ("Réu", "REU"),
    ("Inventariante", "INVENTARIANTE"), ("Outorgante", "OUTORGANTE"), ("Executada", "EXECUTADO"),
])
def test_rotulos_processuais_conhecidos(rotulo, papel):
    content = anonymize_markdown(f"{rotulo}: Mariana Souza Ferreira, brasileira.").content

    assert f"[{papel}_001]" in content


def test_papel_no_pdf_tarjado(tmp_path):
    source = _pdf(tmp_path / "peticao.pdf",
                  "Requerente: MARIANA SOUZA FERREIRA, brasileira, CPF 123.456.789-09.")

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    assert "[REQUERENTE_001]" in _text(result.pdf_path)
    assert result.summary()["by_type"]["REQUERENTE"] == 1


def test_mapa_gravado_pelo_pipeline_restaura_o_anonimizado(tmp_path, monkeypatch):
    """Etapa 6 de ponta a ponta: _anon.md + _mapa.yml -> texto com os dados reais."""
    from src.document_pipeline.restore import load_mapping, restore_ai_answer

    texto = ("Requerente: MARIANA SOUZA FERREIRA, brasileira, CPF 123.456.789-09. "
             "Requerido: ROBERTO ALVES CAMARGO, brasileiro.")
    source = tmp_path / "peticao.txt"
    source.write_text(texto, encoding="utf-8")
    from src.bootstrap import create_services

    create_services().process_file(source, "anonymization", {
        "conversion_engine": "mineru", "output_path": tmp_path,
        "exports": {"markdown": True, "anonymized": True, "yaml": True},
    })

    anon = (tmp_path / "peticao_anon.md").read_text(encoding="utf-8")
    assert "[REQUERENTE_001]" in anon and "[REQUERIDO_001]" in anon and "123.456" not in anon
    restored = restore_ai_answer(anon, load_mapping(tmp_path / "peticao_mapa.yml"))
    assert "Mariana Souza Ferreira" in restored and "Roberto Alves Camargo" in restored
    assert "123.456.789-09" in restored


# --- REAL-1: petição do e-SAJ bloqueada pela conferência ------------------------


ESAJ_RODAPE = ("Este documento é cópia do original, assinado digitalmente por HELENA DUARTE RIBEIRO, "
               "protocolado em 12/03/2025 às 14:35 , sob o número WJMJ12345678901 . Para conferir o "
               "original, acesse o site https://esaj.tjsp.jus.br/pastadigital/pg/abrirConferenciaDocumento.do, "
               "informe o processo 7654321-00.2025.8.26.0100 e código 1A2B3C4D.")


def _esaj_pdf(path: Path) -> Path:
    """Petição fictícia no formato do e-SAJ: timbre (imagem grande) + texto digital + rodapé."""
    with fitz.open() as doc:
        for number in range(2):
            page = doc.new_page()
            timbre = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 60, 80), False)
            timbre.set_rect(timbre.irect, (250, 250, 245))  # fundo claro, quase branco
            page.insert_image(page.rect, pixmap=timbre)
            page.insert_textbox(fitz.Rect(72, 72, 520, 600), (
                f"Página {number + 1}. Requerente: MARIANA SOUZA FERREIRA, brasileira, casada, "
                "portadora do RG 23.456.789-1 e inscrita no CPF sob o nº 123.456.789-09, nos autos "
                "(fls. 12 - ID: 76543210020258260100 nº 7654321-00.2025.8.26.0100), requer a "
                "procedência do pedido nos termos do art. 389 do Código Civil."), fontname="helv", fontsize=12)
            page.insert_textbox(fitz.Rect(30, 760, 565, 820), ESAJ_RODAPE, fontname="helv", fontsize=8.5)
        doc.save(path)
    return path


@pytest.mark.parametrize("texto", [
    "sob o número WJMJ12345678901 . Para conferir",
    "(fls. 12 - ID: 76543210020258260100 nº",
    "código de barras 23793381286000000000000000000000000000000000",
])
def test_real_1_numero_dentro_de_codigo_maior_nao_e_cpf_nem_rg(texto):
    assert anonymize_markdown(texto).content == texto


def test_real_1_cpf_e_rg_de_verdade_continuam_detectados():
    content = anonymize_markdown("CPF nº123.456.789-09, CPF 12345678909, RG: 23.456.789-1.").content

    assert "123.456.789-09" not in content and "12345678909" not in content
    assert "23.456.789-1" not in content


@pytest.mark.parametrize("processo", ["7654321-00.2025.8.26.0100", "7654321-00.2025.8.26 .0100",
                                      "76543210020258260100"])
def test_real_1_numero_de_processo_e_preservado_em_todas_as_formas(processo):
    texto = f"autos do processo {processo}, em trâmite"
    assert anonymize_markdown(texto).content == texto


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="Tesseract não instalado")
def test_real_1_peticao_esaj_com_timbre_e_tarjada_sem_bloqueio(tmp_path):
    result = redact_pdf(_esaj_pdf(tmp_path / "esaj.pdf"), tmp_path / "tarjado.pdf")

    final = _text(result.pdf_path)
    for dado in ("MARIANA", "FERREIRA", "HELENA", "RIBEIRO", "123.456.789-09", "23.456.789-1"):
        assert dado not in final, dado
    for publico in ("WJMJ12345678901", "7654321-00.2025.8.26.0100", "76543210020258260100"):
        assert publico in final, publico  # protocolo e processo ficam


# --- REAL-2: guia DARE-SP (linha digitável com blocos "NNNNNNNNNNN-D") ----------

# Fictícios. A linha digitável tem blocos de 11 dígitos + "-D"; o número de controle
# contém os mesmos 11 dígitos do terceiro bloco, como na guia real.
DARE_LINHA = "85880000001-1 12345012345-1 98765432101-8 39020250305-9"
DARE_CONTROLE = "298765432101390"


@pytest.mark.parametrize("texto", [
    f"código de barras: {DARE_LINHA}",
    f"número de controle do DARE: {DARE_CONTROLE} valor: R$ 937,68",
])
def test_real_2_linha_digitavel_do_dare_nao_e_cpf(texto):
    assert anonymize_markdown(texto).content == texto


def test_real_2_cpf_seguido_de_hifen_e_texto_continua_detectado():
    content = anonymize_markdown("CPF 123.456.789-09 - residente; CPF 12345678909.").content
    assert "123.456.789-09" not in content and "12345678909" not in content


def test_real_2_guia_dare_e_tarjada_sem_bloqueio(tmp_path):
    source = tmp_path / "dare.pdf"
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_textbox(fitz.Rect(72, 72, 520, 700), (
            f"DARE-SP {DARE_LINHA}\nNome: MARIANA SOUZA FERREIRA, CPF 123.456.789-09\n"
            f"Número do DARE: {DARE_CONTROLE}\nValor Total R$ 937,68\n"
            f"Comprovante: número de controle do DARE: {DARE_CONTROLE} "
            f"código de barras: {DARE_LINHA}"), fontname="helv", fontsize=10)
        doc.save(source)

    result = redact_pdf(source, tmp_path / "tarjado.pdf")

    final = _text(result.pdf_path)
    assert "123.456.789-09" not in final and "MARIANA" not in final
    assert DARE_CONTROLE in final and "98765432101-8" in final  # números da guia ficam


# --- Segundo teste real (contestação, Vara da Família) --------------------------


def test_md_4_placeholder_deformado_pelo_mineru_e_consertado():
    from src.document_pipeline.normalize import fix_placeholders

    texto = "ajuizada por [PEssoA_003] , contato (11) [TELEFONE_02] e [ PESSOA _ 7 ]; ver [SECAO_1]."
    assert fix_placeholders(texto) == (
        "ajuizada por [PESSOA_003] , contato (11) [TELEFONE_002] e [PESSOA_007]; ver [SECAO_1].")


def test_md_4_restauracao_funciona_depois_do_mineru_deformar(tmp_path, monkeypatch):
    from src.core.models.document import DocumentResult
    from src.services.pipeline_engine import PipelineEngine

    engine = PipelineEngine(MagicMock(), MagicMock(), MagicMock(), MagicMock())
    source = tmp_path / "contestacao.pdf"
    source.touch()
    converted = DocumentResult(original_path=source,
                               content="<!-- PAGE:1 -->\n\nAjuizada por [PEssoA_003] contra o réu.",
                               mapping={"MARIANA SOUZA FERREIRA": "[PESSOA_003]"})
    monkeypatch.setattr(engine, "_run_conversion", lambda *_: converted)

    engine._run_official_pipeline(source, {"conversion_engine": "mineru", "output_path": tmp_path,
                                           "exports": {"markdown": True, "anonymized": True}})

    assert "MARIANA SOUZA FERREIRA" in (tmp_path / "contestacao.md").read_text(encoding="utf-8")
    assert "[PESSOA_003]" in (tmp_path / "contestacao_anon.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("titulo", [
    "AGRAVO DE INSTRUMENTO - REGULAMENTAÇÃO DE GUARDA E VISITAS - TUTELA DE URGÊNCIA",
    "INSURGÊNCIA DO AUTOR CONTRA O REGIME DE CONVIVÊNCIA FIXADO",
    "NECESSIDADE DE DILAÇÃO PROBATÓRIA",
    "AÇÃO DE REGULAMENTAÇÃO DE GUARDA, VISITAS, E OFERTA DE ALIMENTOS",
    "DA PRESERVAÇÃO DO VÍNCULO PATERNO",
    "ACOLHIMENTO PARCIAL DA PRETENSÃO",
])
def test_anon_009_trecho_juridico_em_maiusculas_nao_vira_pessoa(titulo):
    assert anonymize_markdown(titulo).content == titulo


@pytest.mark.parametrize("texto, nome", [
    ("assinado por MARIA DA CONCEIÇÃO SANTOS em juízo", "MARIA DA CONCEIÇÃO SANTOS"),
    ("assinado por JOÃO DE ASSUNÇÃO PEREIRA em juízo", "JOÃO DE ASSUNÇÃO PEREIRA"),
    ("compareceu ZENWAL MONTALVO TORDESI à audiência", "ZENWAL MONTALVO TORDESI"),
])
def test_anon_009_nomes_em_maiusculas_continuam_detectados(texto, nome):
    assert nome not in anonymize_markdown(texto).content


@pytest.mark.parametrize("texto, perfil", [
    ("siga @pavani_adv no Instagram", "@pavani_adv"),
    ("perfil @fulano.silva", "@fulano.silva"),
])
def test_anon_010_perfil_de_rede_social_e_anonimizado(texto, perfil):
    content = anonymize_markdown(texto).content
    assert perfil not in content and "[PERFIL_001]" in content


def test_anon_010_email_continua_sendo_email():
    content = anonymize_markdown("e-mail contato@exemplo.com.br").content
    assert "[EMAIL_001]" in content and "PERFIL" not in content


@pytest.mark.parametrize("texto, nome", [
    ("após o falecimento de Zenwal Montalvo Tordesi, avó materna", "Zenwal Montalvo Tordesi"),
    ("a genitora Beatriz Nogueira Prado manifestou", "Beatriz Nogueira Prado"),
    ("sua tia Odete Ramalho Siqueira cuida do menor", "Odete Ramalho Siqueira"),
    ("o cônjuge Zenwal Montalvo Tordesi declarou", "Zenwal Montalvo Tordesi"),
    ("herdeira: Odete Ramalho Siqueira, brasileira", "Odete Ramalho Siqueira"),
])
def test_anon_011_nome_apos_parentesco_e_anonimizado(texto, nome):
    assert nome not in anonymize_markdown(texto).content


@pytest.mark.parametrize("texto", [
    "a genitora do menor manifestou o desejo",
    "sua tia materna, especialmente diante da situação",
    "o convívio paterno é essencial",
])
def test_anon_011_parentesco_sem_nome_nao_muda_nada(texto):
    assert anonymize_markdown(texto).content == texto
