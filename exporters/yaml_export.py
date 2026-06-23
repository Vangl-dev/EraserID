from pathlib import Path

import yaml


def salvar_mapa_yaml(
    mapa,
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
        pasta_saida
        / f"{arquivo_original.stem}_mapa.yml"
    )

    with open(
        destino,
        "w",
        encoding="utf-8",
    ) as f:

        yaml.dump(
            mapa,
            f,
            allow_unicode=True,
            sort_keys=False,
        )

    return destino