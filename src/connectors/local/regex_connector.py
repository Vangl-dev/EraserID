import re
from dataclasses import dataclass, field
from pathlib import Path

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult


@dataclass
class AnonymizationStats:
    total_replacements: int = 0
    categories_found: dict[str, int] = field(default_factory=dict)
    entities_found: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "total_replacements": self.total_replacements,
            "categories_found": self.categories_found,
            "entities_found": self.entities_found,
        }


CPF = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
TELEFONE = re.compile(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}")
CNPJ = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b")
PROCESSO = re.compile(r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b")
RG = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}-?\d\b")
OAB = re.compile(r"\b\d{4,6}/[A-Z]{2}\b")
PLACA = re.compile(r"\b[A-Z]{3}-?\d[A-Z0-9]\d{2}\b")
NIT = re.compile(r"\b\d{3}\.?\d{5}\.?\d{2}-?\d\b")
PIS = re.compile(r"\b\d{3}\.?\d{5}\.?\d{2}-?\d\b")
CNH = re.compile(r"\b\d{3}\.\d{6}\.\d{3}-?\d{2}\b")
IP_ADDRESS = re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")


class RegexConnector:
    @property
    def name(self) -> str:
        return "RegexAnonymizer"

    @property
    def capabilities(self) -> set[Capability]:
        return {Capability.ANONYMIZATION}

    def connect(self) -> bool:
        return True

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        content = kwargs.get("content", "")
        texto, mapa, stats = self._anonimizar(content)

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={"connector": self.name, "anonymization_stats": stats.to_dict()},
            anonymized=True,
            mapping=mapa,
        )

    def can_process(self, file_path: Path) -> bool:
        return True

    def disconnect(self) -> None:
        pass

    def _anonimizar(self, texto: str) -> tuple[str, dict[str, str], AnonymizationStats]:
        mapa: dict[str, str] = {}
        stats = AnonymizationStats()
        contador = {
            "CPF": 1,
            "CNPJ": 1,
            "EMAIL": 1,
            "TELEFONE": 1,
            "PROCESSO": 1,
            "RG": 1,
            "OAB": 1,
            "PLACA": 1,
            "NIT": 1,
            "PIS": 1,
            "CNH": 1,
            "IP": 1,
        }

        padroes = [
            (PROCESSO, "PROCESSO"),
            (CPF, "CPF"),
            (CNPJ, "CNPJ"),
            (EMAIL, "EMAIL"),
            (TELEFONE, "TELEFONE"),
            (RG, "RG"),
            (OAB, "OAB"),
            (PLACA, "PLACA"),
            (NIT, "NIT"),
            (PIS, "PIS"),
            (CNH, "CNH"),
            (IP_ADDRESS, "IP"),
        ]

        def substituir(regex, prefixo, texto):
            def repl(match):
                valor = match.group()
                chave = f"{prefixo}_{contador[prefixo]:03d}"
                contador[prefixo] += 1
                mapa[chave] = valor
                stats.total_replacements += 1
                stats.categories_found[prefixo] = stats.categories_found.get(prefixo, 0) + 1
                if prefixo not in stats.entities_found:
                    stats.entities_found.append(prefixo)
                return f"[{chave}]"

            return regex.sub(repl, texto)

        for regex, prefixo in padroes:
            texto = substituir(regex, prefixo, texto)

        return texto, mapa, stats
