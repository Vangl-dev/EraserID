import pytest
from pathlib import Path

from src.connectors.local.pymupdf_connector import (
    PyMuPDFConnector,
    _extrair_blocos_pdf,
    _aplicar_heuristicas_blocos,
    _aplicar_heuristicas_markdown,
    _classificar_cabecalho,
    _eh_lista,
    _eh_numero_pagina,
    _eh_metadado,
    _mesclar_palavras_separadas,
)


FIXTURES_DIR = Path("tests/fixtures/pdf")


class TestExtrairBlocosPDF:
    def test_extrai_blocos_de_pdf(self):
        blocos = _extrair_blocos_pdf(str(FIXTURES_DIR / "tj" / "acordao_simples.pdf"))
        assert len(blocos) > 0
        assert all("texto" in b for b in blocos)
        assert all("y0" in b for b in blocos)
        assert all("fonte_tamanho" in b for b in blocos)

    def test_blocos_contem_metadados(self):
        blocos = _extrair_blocos_pdf(str(FIXTURES_DIR / "tj" / "acordao_simples.pdf"))
        for b in blocos:
            assert b["altura"] > 0
            assert b["largura"] > 0
            assert b["pagina"] >= 0


class TestClassificarCabecalho:
    def test_clausula_eh_cabecalho(self):
        assert _classificar_cabecalho("CLÁUSULA 1ª - OBJETO", 11.0, 11.0, False) == "##"

    def test_ementa_eh_cabecalho(self):
        assert _classificar_cabecalho("EMENTA", 11.0, 11.0, False) == "##"

    def test_acordao_eh_cabecalho(self):
        assert _classificar_cabecalho("ACÓRDÃO Nº 123", 11.0, 11.0, False) == "##"

    def test_texto_longo_nao_eh_cabecalho(self):
        texto = "A" * 130
        assert _classificar_cabecalho(texto, 11.0, 11.0, False) is None

    def test_inicio_preposicao_nao_eh_cabecalho(self):
        assert _classificar_cabecalho("da Justiça de São Paulo:", 11.0, 11.0, False) is None
        assert _classificar_cabecalho("do Ministério Público:", 11.0, 11.0, False) is None

    def test_todos_maiusculos_eh_cabecalho(self):
        assert _classificar_cabecalho("DOS FATOS", 11.0, 11.0, False) is not None

    def test_roman_numerals_eh_cabecalho(self):
        assert _classificar_cabecalho("I – Disposição Geral", 11.0, 11.0, False) == "##"
        assert _classificar_cabecalho("III – Cláusula", 11.0, 11.0, False) == "##"


class TestEhLista:
    def test_item_numerado(self):
        eh, texto = _eh_lista("1. Ação de indenização")
        assert eh is True
        assert "1." in texto

    def test_item_com_letra(self):
        eh, texto = _eh_lista("a) Procedência dos pedidos")
        assert eh is True
        assert "a)" in texto

    def test_item_com_parentese(self):
        eh, texto = _eh_lista("(1) Primeiro item")
        assert eh is True

    def test_item_com_bullet(self):
        eh, texto = _eh_lista("• Item de lista")
        assert eh is True

    def test_texto_normal_nao_eh_lista(self):
        eh, _ = _eh_lista("Texto normal de parágrafo")
        assert eh is False


class TestEhNumeroPagina:
    def test_fls(self):
        assert _eh_numero_pagina("Fls.: 1") is True

    def test_id_pag(self):
        assert _eh_numero_pagina("ID. 66e9341 - Pág. 1") is True

    def test_numero_processo(self):
        assert _eh_numero_pagina("Número do processo: 12345") is True

    def test_url(self):
        assert _eh_numero_pagina("https://pje.trt2.jus.br/consulta") is True

    def test_texto_normal(self):
        assert _eh_numero_pagina("Texto normal do documento") is False


class TestEhMetadado:
    def test_relator(self):
        assert _eh_metadado("Relator: Des. Pedro Santos") is True

    def test_apelante(self):
        assert _eh_metadado("Apelante: Empresa ABC") is True

    def test_processo(self):
        assert _eh_metadado("Processo: 1001234-56.2024.8.26.0100") is True

    def test_registro(self):
        assert _eh_metadado("REGISTRO Nº 456.789") is True

    def test_texto_normal(self):
        assert _eh_metadado("Texto normal do parágrafo") is False


class TestMesclarPalavrasSeparadas:
    def test_mescla_palavras(self):
        linhas = ["Texto que", "continua na próxima"]
        resultado = _mesclar_palavras_separadas(linhas)
        assert len(resultado) == 1
        assert "Texto que continua" in resultado[0]

    def test_nao_mescla_se_ponto(self):
        linhas = ["Frase final.", "Nova frase."]
        resultado = _mesclar_palavras_separadas(linhas)
        assert len(resultado) == 2

    def test_nao_mescla_lista(self):
        linhas = ["Item anterior", "1. Novo item"]
        resultado = _mesclar_palavras_separadas(linhas)
        assert len(resultado) == 2


class TestAplicarHeuristicasMarkdown:
    def test_remove_numeros_pagina(self):
        texto = "Fls.: 1\nTexto normal\nID. 123 - Pág. 1"
        resultado = _aplicar_heuristicas_markdown(texto)
        assert "Fls" not in resultado
        assert "Texto normal" in resultado

    def test_detecta_clausula(self):
        texto = "CLÁUSULA 1ª - OBJETO"
        resultado = _aplicar_heuristicas_markdown(texto)
        assert "##" in resultado

    def test_detecta_lista_numerada(self):
        texto = "1. Primeiro item\n2. Segundo item"
        resultado = _aplicar_heuristicas_markdown(texto)
        assert "1." in resultado
        assert "2." in resultado


class TestAplicarHeuristicasBlocos:
    def test_gera_markdown_legivel(self):
        blocos = _extrair_blocos_pdf(str(FIXTURES_DIR / "tj" / "acordao_simples.pdf"))
        resultado = _aplicar_heuristicas_blocos(blocos)
        assert len(resultado) > 0
        assert "# " in resultado
        assert "## " in resultado

    def test_remove_excesso_linhas_vazias(self):
        blocos = _extrair_blocos_pdf(str(FIXTURES_DIR / "tj" / "acordao_simples.pdf"))
        resultado = _aplicar_heuristicas_blocos(blocos)
        assert "\n\n\n" not in resultado


class TestPyMuPDFConnectorProcess:
    @pytest.fixture
    def connector(self):
        return PyMuPDFConnector()

    def test_processa_acordao(self, connector):
        result = connector.process(FIXTURES_DIR / "tj" / "acordao_simples.pdf")
        assert result.content is not None
        assert len(result.content) > 0
        assert "##" in result.content
        assert "#" in result.content

    def test_processa_contrato(self, connector):
        result = connector.process(FIXTURES_DIR / "contratos" / "contrato_consultoria.pdf")
        assert result.content is not None
        assert "CLÁUSULA" in result.content or "##" in result.content

    def test_processa_peticao(self, connector):
        result = connector.process(FIXTURES_DIR / "peticoes" / "peticao_simples.pdf")
        assert result.content is not None
        assert "DOS FATOS" in result.content or "##" in result.content

    def test_processa_jucesp(self, connector):
        result = connector.process(FIXTURES_DIR / "jucesp" / "jucesp_simples.pdf")
        assert result.content is not None
        assert len(result.content) > 0

    def test_processa_matricula(self, connector):
        result = connector.process(FIXTURES_DIR / "matriculas" / "matricula_simples.pdf")
        assert result.content is not None
        assert len(result.content) > 0

    def test_processa_com_metricas(self, connector):
        result = connector.process(FIXTURES_DIR / "tj" / "acordao_simples.pdf")
        assert result.metrics is not None
        assert result.metrics.pages_detected > 0
        assert result.metrics.words > 0
