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