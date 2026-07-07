from pathlib import Path

import yaml

from src.core.models.document import DocumentResult


class YAMLExporter:
    @property
    def name(self) -> str:
        return "YAML"

    @property
    def output_format(self) -> str:
        return "yml"

    def export(self, document: DocumentResult, output_path: Path) -> Path:
        if not document.mapping:
            raise ValueError("Documento não possui mapeamento de anonimização")

        output_path.mkdir(parents=True, exist_ok=True)
        destino = output_path / f"{document.original_path.stem}_mapa.yml"

        with open(destino, "w", encoding="utf-8") as f:
            yaml.dump(
                document.mapping,
                f,
                allow_unicode=True,
                sort_keys=False,
            )

        return destino
