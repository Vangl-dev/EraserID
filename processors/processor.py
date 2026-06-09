from converters.converter import (
    converter_para_markdown,
    salvar_markdown,
    salvar_markdown_anon,
)

from anonymizer.anonymizer import anonimizar

from exporters.yaml_export import (
    salvar_mapa_yaml,
)


def processar_arquivo(arquivo):
    markdown = converter_para_markdown(arquivo)

    anonimizado, mapa = anonimizar(markdown)

    md_original = salvar_markdown(
        markdown,
        arquivo
    )

    md_anon = salvar_markdown_anon(
        anonimizado,
        arquivo
    )

    yaml_saida = salvar_mapa_yaml(
        mapa,
        arquivo
    )

    return {
        "markdown": md_original,
        "anon": md_anon,
        "yaml": yaml_saida,
    }
from pathlib import Path


def processar_pasta(pasta):
    pasta = Path(pasta)

    processados = 0
    erros = 0

    extensoes = {
        ".pdf",
        ".docx",
        ".odt",
        ".txt",
        ".html",
        ".htm",
    }

    for arquivo in pasta.rglob("*"):
        if not arquivo.is_file():
            continue

        if arquivo.suffix.lower() not in extensoes:
            continue

        try:
            processar_arquivo(
                str(arquivo)
            )
            processados += 1

        except Exception:
            erros += 1

    return {
        "processados": processados,
        "erros": erros,
    }
