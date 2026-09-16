from pathlib import Path

import fitz
from markitdown import MarkItDown

from src.connectors.local.pymupdf_connector import (
    _extrair_blocos_pdf,
    _aplicar_heuristicas_blocos,
    _aplicar_heuristicas_markdown,
)


def converter_pdf(arquivo):
    blocos = _extrair_blocos_pdf(arquivo)

    if blocos:
        return _aplicar_heuristicas_blocos(blocos)

    pdf = fitz.open(arquivo)
    texto = ""
    for pagina in pdf:
        texto += pagina.get_text()
    pdf.close()

    return _aplicar_heuristicas_markdown(texto)


def converter_para_markdown(arquivo):
    arquivo = Path(arquivo)

    if arquivo.suffix.lower() == ".pdf":
        return converter_pdf(
            str(arquivo)
        )

    md = MarkItDown()

    resultado = md.convert(
        str(arquivo)
    )

    return resultado.text_content


def salvar_markdown(
    texto,
    arquivo_original,
    pasta_saida=None,
):

    arquivo_original = Path(arquivo_original)

    if pasta_saida is None:
        pasta_saida = Path("output")

    pasta_saida = Path(pasta_saida)

    pasta_saida.mkdir(
        parents=True,
        exist_ok=True,
    )

    destino = (
        pasta_saida /
        f"{arquivo_original.stem}.md"
    )

    destino.write_text(
        texto,
        encoding="utf-8",
    )

    return destino


def salvar_markdown_anon(
    texto,
    arquivo_original,
    pasta_saida=None,
):

    arquivo_original = Path(arquivo_original)

    if pasta_saida is None:
        pasta_saida = Path("output")

    pasta_saida = Path(pasta_saida)

    pasta_saida.mkdir(
        parents=True,
        exist_ok=True,
    )

    destino = (
        pasta_saida /
        f"{arquivo_original.stem}_anon.md"
    )

    destino.write_text(
        texto,
        encoding="utf-8",
    )

    return destino