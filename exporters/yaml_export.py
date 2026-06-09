from pathlib import Path
import yaml


def salvar_mapa_yaml(mapa, arquivo_original):
    arquivo_original = Path(arquivo_original)

    pasta_saida = Path("output") / arquivo_original.stem
    pasta_saida.mkdir(parents=True, exist_ok=True)

    destino = pasta_saida / f"{arquivo_original.stem}_mapa.yml"

    with open(destino, "w", encoding="utf-8") as f:
        yaml.dump(
            mapa,
            f,
            allow_unicode=True,
            sort_keys=False,
        )

    return destino
