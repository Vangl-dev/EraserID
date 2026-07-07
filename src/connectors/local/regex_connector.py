import re
from pathlib import Path

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult

CPF = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
TELEFONE = re.compile(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}")
CNPJ = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b")
PROCESSO = re.compile(r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b")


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
        texto, mapa = self._anonimizar(content)

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={"connector": self.name},
            anonymized=True,
            mapping=mapa,
        )

    def can_process(self, file_path: Path) -> bool:
        return True

    def disconnect(self) -> None:
        pass

    def _anonimizar(self, texto: str) -> tuple[str, dict[str, str]]:
        mapa: dict[str, str] = {}
        contador = {
            "CPF": 1,
            "CNPJ": 1,
            "EMAIL": 1,
            "TELEFONE": 1,
            "PROCESSO": 1,
        }

        def substituir(regex, prefixo, texto):
            def repl(match):
                valor = match.group()
                chave = f"{prefixo}_{contador[prefixo]:03d}"
                contador[prefixo] += 1
                mapa[chave] = valor
                return f"[{chave}]"

            return regex.sub(repl, texto)

        texto = substituir(PROCESSO, "PROCESSO", texto)
        texto = substituir(CPF, "CPF", texto)
        texto = substituir(CNPJ, "CNPJ", texto)
        texto = substituir(EMAIL, "EMAIL", texto)
        texto = substituir(TELEFONE, "TELEFONE", texto)

        return texto, mapa
