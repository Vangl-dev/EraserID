from pathlib import Path

from markitdown import MarkItDown


def converter_para_markdown(arquivo):
    md = MarkItDown()

    resultado = md.convert(arquivo)

    return resultado.text_content


def salvar_markdown(texto, arquivo_original):
    arquivo_original = Path(arquivo_original)

    pasta_saida = Path("output") / arquivo_original.stem
    pasta_saida.mkdir(parents=True, exist_ok=True)

    destino = pasta_saida / f"{arquivo_original.stem}.md"

    destino.write_text(
        texto,
        encoding="utf-8"
    )

    return destino


def salvar_markdown_anon(texto, arquivo_original):
    arquivo_original = Path(arquivo_original)

    pasta_saida = Path("output") / arquivo_original.stem
    pasta_saida.mkdir(parents=True, exist_ok=True)

    destino = pasta_saida / f"{arquivo_original.stem}_anon.md"

    destino.write_text(
        texto,
        encoding="utf-8"
    )

    return destino