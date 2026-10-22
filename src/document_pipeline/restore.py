"""
Restauração dos dados reais na resposta da IA (etapa 6).

A IA recebe o Markdown com placeholders e responde usando-os ("[REQUERENTE_001]
deve..."). Aqui, no computador, os placeholders voltam a ser os dados reais a
partir do ``_mapa.yml`` do documento. Nada disso sai da máquina.
"""

import re
from pathlib import Path

import yaml

from src.document_pipeline.anonymize import is_person_placeholder

# A IA pode tirar os colchetes, mudar maiúsculas ou a quantidade de zeros.
LOOSE_PLACEHOLDER = re.compile(r"\[?\b([A-Za-z]{2,})_(\d{1,3})\b\]?")
_LOWERCASE_WORDS = {"de", "da", "do", "dos", "das", "e", "von", "van"}


def _title_case(name: str) -> str:
    """ "JOSÉ DA SILVA" -> "José da Silva" (partículas em minúsculas)."""
    words = []
    for word in name.split():
        lower = word.lower()
        words.append(lower if lower in _LOWERCASE_WORDS
                     else "-".join(part.capitalize() for part in lower.split("-")))
    return " ".join(words)


def load_mapping(path: Path) -> dict[str, str]:
    """Lê o ``_mapa.yml`` (dado original -> placeholder) gravado pelo app."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(
        isinstance(placeholder, str) and placeholder.startswith("[") for placeholder in data.values()
    ):
        raise ValueError(f"{Path(path).name} não parece um mapa do EraserID (_mapa.yml).")
    return {str(original): placeholder for original, placeholder in data.items()}


def restore_ai_answer(text: str, mapping: dict[str, str], title_case_names: bool = True) -> str:
    """Troca os placeholders da resposta da IA pelos dados reais.

    Só são trocados placeholders que existem no mapa; o resto do texto fica
    igual. Formas curtas de um nome usam o mesmo placeholder: vale o nome
    completo, registrado primeiro.
    """
    originals: dict[str, str] = {}
    for original, placeholder in mapping.items():
        originals.setdefault(placeholder, original)

    def replace(match: re.Match) -> str:
        key = f"[{match.group(1).upper()}_{int(match.group(2)):03d}]"
        original = originals.get(key)
        if original is None:
            return match.group(0)
        if title_case_names and is_person_placeholder(key) and original.isupper():
            return _title_case(original)
        return original

    return LOOSE_PLACEHOLDER.sub(replace, text)
