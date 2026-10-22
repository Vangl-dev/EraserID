"""Limpeza do Markdown devolvido pelo MinerU (etapa 4)."""

from src.document_pipeline.normalize import (
    collapse_repeated_placeholders,
    normalize_markdown,
    remove_repeated_page_lines,
    unwrap_prose_code_blocks,
)


def _pages(*bodies: str) -> str:
    return "\n\n".join(f"<!-- PAGE:{n} -->\n\n{body}" for n, body in enumerate(bodies, 1))


SUJEITOS = ["A Requerente", "O Requerido", "A testemunha", "O perito", "A defesa"]
ACOES = ["narrou os fatos", "juntou documentos", "impugnou o laudo", "pediu prazo",
         "apresentou memoriais"]


def _corpo(n: int) -> str:
    """Quatro parágrafos distintos por página, como num processo real."""
    return "\n\n".join(
        f"{SUJEITOS[(n + k) % 5]} {ACOES[(2 * n + k) % 5]} na fase {'abcdefgh'[k + n]} ({k})."
        for k in range(4)
    )


def test_bloco_txt_com_paragrafo_vira_texto_normal():
    markdown = "## I. DAS PARTES\n\n```txt\nRequerente: [PESSOA_001], brasileira.\n```\n"

    assert unwrap_prose_code_blocks(markdown) == "## I. DAS PARTES\n\nRequerente: [PESSOA_001], brasileira.\n"


def test_bloco_sem_linguagem_tambem_e_desembrulhado():
    assert unwrap_prose_code_blocks("```\nTexto da petição.\n```") == "Texto da petição."


def test_bloco_de_codigo_com_linguagem_e_mantido():
    markdown = "```python\nprint('oi')\n```"

    assert unwrap_prose_code_blocks(markdown) == markdown


def test_marcadores_repetidos_em_sequencia_viram_um_so():
    texto = "Requerente: [PESSOA_003] [PESSOA_003], residente na [ENDERECO_001]  [ENDERECO_001]."

    assert collapse_repeated_placeholders(texto) == "Requerente: [PESSOA_003], residente na [ENDERECO_001]."


def test_marcadores_iguais_separados_por_texto_sao_mantidos():
    texto = "[CPF_001] e depois [CPF_001]"

    assert collapse_repeated_placeholders(texto) == texto


def test_rodape_repetido_fica_so_na_primeira_pagina():
    rodape = "Documento assinado digitalmente por [PESSOA_001] em 10/03/2024, código {codigo}."
    codigos = ["4F2A9C", "B71D03", "0E55AA", "93C1F7"]
    markdown = _pages(*(f"{_corpo(n)}\n\n{rodape.format(codigo=c)}" for n, c in enumerate(codigos)))

    result = remove_repeated_page_lines(markdown)

    assert result.count("Documento assinado digitalmente") == 1
    for n in range(1, 5):
        assert f"<!-- PAGE:{n} -->" in result
    assert result.count("(0).") == 4 and result.count("(3).") == 4


def test_numeracao_de_pagina_e_removida():
    markdown = _pages(*(f"Página {n} de 3\n\n{_corpo(n)}" for n in range(1, 4)))

    result = remove_repeated_page_lines(markdown)

    assert "Página" not in result
    assert result.count("(3).") == 3


def test_documento_curto_nao_perde_linhas_repetidas():
    markdown = _pages("Cabeçalho\n\nTexto 1.", "Cabeçalho\n\nTexto 2.")

    assert remove_repeated_page_lines(markdown).count("Cabeçalho") == 2


def test_linha_repetida_no_meio_da_pagina_e_mantida():
    markdown = _pages(*(
        f"Abertura {n}a.\n\nSegunda linha {n}b.\n\nCláusula padrão repetida.\n\n"
        f"Penúltima {n}c.\n\nÚltima {n}d."
        for n in range(1, 5)
    ))

    assert remove_repeated_page_lines(markdown).count("Cláusula padrão repetida.") == 4


def test_tabela_que_continua_nas_paginas_seguintes_nao_perde_linhas():
    linha = "| 0{n}/06 | 10/0{n}/2024 | [PESSOA_004] | [CPF_002] | 8.125,00 |"
    markdown = _pages(*(f"{linha.format(n=n)}\n{linha.format(n=n + 4)}\n\n{_corpo(n)}" for n in range(1, 5)))

    assert remove_repeated_page_lines(markdown).count("[PESSOA_004]") == 8


def test_normalize_markdown_aplica_as_limpezas():
    markdown = _pages(
        "Página 1 de 3\n\n```txt\nRequerente: [PESSOA_001] [PESSOA_001].\n```",
        "Página 2 de 3\n\nTexto.",
        "Página 3 de 3\n\nFim.",
    )

    result = normalize_markdown(markdown)

    assert "```" not in result
    assert "Requerente: [PESSOA_001]." in result
    assert "Página 2 de 3" not in result


def test_tabela_com_cabecalho_vazio_usa_a_primeira_linha_como_cabecalho():
    """MD-2: o MarkItDown gera "|  |" + separador quando o DOCX não marca cabeçalho."""
    markdown = "|  |\n| --- | --- | --- |\n| Parcela | Devedor | CPF |\n| 01/06 | [PESSOA_003] | [CPF_002] |"

    result = normalize_markdown(markdown)

    assert result.splitlines()[:3] == [
        "| Parcela | Devedor | CPF |",
        "| --- | --- | --- |",
        "| 01/06 | [PESSOA_003] | [CPF_002] |",
    ]


# --- MD-3: artefatos vistos num despacho real do e-SAJ convertido pelo MinerU ---

from src.document_pipeline.normalize import fix_mineru_artifacts, join_wrapped_lines  # noqa: E402


def test_cifrao_escapado_volta_ao_normal():
    assert fix_mineru_artifacts(r"no valor de R\$ 578,01 para") == "no valor de R$ 578,01 para"


def test_numerais_romanos_unicode_viram_letras_e_espaco_duplo_some():
    assert fix_mineru_artifacts("Ⅲ decisão definitiva") == "III decisão definitiva"
    assert fix_mineru_artifacts("ⅢI  decisão definitiva") == "III decisão definitiva"  # visto no MinerU
    assert fix_mineru_artifacts("IV  certidão de trânsito") == "IV certidão de trânsito"


def test_dois_pontos_duplicados():
    assert fix_mineru_artifacts("Exequente: : Fulano") == "Exequente: Fulano"


def test_titulo_longo_demais_vira_paragrafo():
    longo = "# TRIBUNAL DE JUSTIÇA DO ESTADO COMARCA DE TAL FORO CENTRAL VARA DE FAZENDA " + "X " * 40
    assert not fix_mineru_artifacts(longo).startswith("#")
    assert fix_mineru_artifacts("## DECISÃO") == "## DECISÃO"


def test_tabela_e_codigo_nao_perdem_espacos():
    linha = "| 01/06 |  10/04/2024 | valor |"
    assert fix_mineru_artifacts(linha) == linha


def test_paragrafo_quebrado_no_meio_e_juntado():
    texto = ("Destaco que a tramitação das requisições de\npequeno valor se dará nos apensos,\n"
             "devendo os advogados observarem o prazo.\n\nNovo parágrafo.")

    assert join_wrapped_lines(texto) == (
        "Destaco que a tramitação das requisições de pequeno valor se dará nos apensos, "
        "devendo os advogados observarem o prazo.\n\nNovo parágrafo.")


def test_linhas_que_nao_sao_continuacao_ficam_separadas():
    texto = ("Documentação a anexar:\n\nI - sentença;\nII - certidão;\n"
             "Prazo: dez dias.\nIntime-se\n| a | b |\n| c | d |\n<!-- PAGE:2 -->\ntexto")

    assert join_wrapped_lines(texto) == texto
