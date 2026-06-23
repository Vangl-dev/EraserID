from converters.converter import (
    converter_para_markdown,
    salvar_markdown,
    salvar_markdown_anon,
)

from anonymizer.anonymizer import anonimizar

from exporters.yaml_export import (
    salvar_mapa_yaml,
)


def processar_arquivo(
    arquivo,
    gerar_md=True,
    gerar_anon=True,
    gerar_yaml=True,
    pasta_saida=None,
):
    markdown = converter_para_markdown(
        arquivo
    )

    anonimizado, mapa = anonimizar(
        markdown
    )

    resultado = {}

    if gerar_md:
        resultado["markdown"] = salvar_markdown(
            markdown,
            arquivo,
            pasta_saida=pasta_saida,
        )

    if gerar_anon:
        resultado["anon"] = salvar_markdown_anon(
            anonimizado,
            arquivo,
            pasta_saida=pasta_saida,
        )
    if gerar_yaml:
        resultado["yaml"] = salvar_mapa_yaml(
            mapa,
            arquivo,
            pasta_saida=pasta_saida,
        )

    return resultado

from pathlib import Path


def processar_pasta(
    pasta,
    gerar_md=True,
    gerar_anon=True,
    gerar_yaml=True,
    pasta_saida=None,
):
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
                str(arquivo),
                gerar_md=gerar_md,
                gerar_anon=gerar_anon,
                gerar_yaml=gerar_yaml,
                pasta_saida=pasta_saida,
            )

            processados += 1

        except Exception as e:
            print(
                f"Erro ao processar {arquivo}: {e}"
            )

            erros += 1

    return {
        "processados": processados,
        "erros": erros,
    }