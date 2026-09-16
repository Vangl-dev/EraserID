import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult, AnonymizationState

DEBUG_ENABLED = os.environ.get("ERASERID_DEBUG_ANONYMIZATION", "").lower() in (
    "1",
    "true",
    "yes",
)
logger = logging.getLogger("eraserid.anonymization")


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
TELEFONE = re.compile(r"(?:\+55\s?)?\(?\d{2}\)?\s?\d{4,5}[\s\-]?\d{4}")
CNPJ = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b")
PROCESSO = re.compile(r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b")
RG = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}-?\d\b")
OAB = re.compile(
    r"(?:OAB[/\-][A-Z]{2}\s*(?:n[oº°]?\s*)?\.?\d{3,6}|OAB\s+n[oº°]?\s*\.?\d{3,6}(?:[/\-][A-Z]{2})?|\d{4,6}/[A-Z]{2})"
)
PLACA = re.compile(r"\b[A-Z]{3}-?\d[A-Z0-9]\d{2}\b")
NIT = re.compile(r"\b\d{3}\.?\d{5}\.?\d{2}-?\d\b")
PIS = re.compile(r"\b\d{3}\.?\d{5}\.?\d{2}-?\d\b")
CNH = re.compile(r"\b\d{3}\.\d{6}\.\d{3}-?\d{2}\b")
IP_ADDRESS = re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")


EXCLUDED_TERMS = {
    "juízo", "juiz", "juíza", "juiza",
    "excelência", "excelencia",
    "meritíssimo", "meritissimo",
    "vara", "tribunal", "foro", "comarca",
    "doutor", "doutora", "dr", "dra",
    "desembargador", "desembargadora",
    "relator", "relatora",
    "recorrente", "recorrido",
    "recorrentes", "recorridos",
    "apelante", "apelado",
    "apelantes", "apelados",
    "requerente", "requerido",
    "requerentes", "requeridos",
    "impetrante", "impetrado",
    "exequente", "executado",
    "executada",
    "réu", "ré",
    "autor", "autora",
    "reclamante", "reclamado",
    "reclamantes", "reclamados",
    "advogado", "advogada",
    "procurador", "procuradora",
    "inventariante", "inventariados",
    "outorgante", "outorgado",
    "outorgantes", "outorgados",
    "depoente",
    "perito", "perita",
    "vossa", "vossas",
    "senhoria", "senhorio",
    "ilustríssimo", "ilustrissima",
    "magnífico", "magnifico",
    "prezado", "prezada",
    "prezados", "prezadas",
    "muito", "moço", "moça",
}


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

        if DEBUG_ENABLED:
            logger.debug(
                "[RegexConnector] Recebido: %d chars, preview: %.200s...",
                len(content),
                content[:200],
            )

        texto, mapa, stats = self._anonimizar(content)

        if DEBUG_ENABLED:
            logger.debug(
                "[RegexConnector] Resultado: %d substituições, entidades: %s",
                stats.total_replacements,
                stats.categories_found,
            )
            for chave, valor in mapa.items():
                logger.debug("[RegexConnector]   %s -> %s", chave, valor)

        state = (
            AnonymizationState.PROCESSED_WITH_CHANGES
            if mapa
            else AnonymizationState.PROCESSED_NO_CHANGES
        )

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={"connector": self.name, "anonymization_stats": stats.to_dict()},
            anonymization_state=state,
            mapping=mapa if mapa else None,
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
                stats.categories_found[prefixo] = (
                    stats.categories_found.get(prefixo, 0) + 1
                )
                if prefixo not in stats.entities_found:
                    stats.entities_found.append(prefixo)

                substituto = f"[{chave}]"

                if match.start() > 0:
                    char_antes = texto[match.start() - 1]
                    if char_antes not in (" ", "\n", "\t", "(", "["):
                        substituto = " " + substituto

                if match.end() < len(texto):
                    char_depois = texto[match.end()]
                    if char_depois not in (" ", "\n", "\t", ")", "]", ".", ",", ";", ":", "!", "?"):
                        substituto = substituto + " "

                return substituto

            return regex.sub(repl, texto)

        for regex, prefixo in padroes:
            texto = substituir(regex, prefixo, texto)

        return texto, mapa, stats


class SpacyConnector:
    """Connector that uses spaCy NER for enhanced anonymization."""

    def __init__(self):
        self._nlp = None
        self._available = False

    @property
    def name(self) -> str:
        return "SpacyAnonymizer"

    @property
    def capabilities(self) -> set[Capability]:
        return {Capability.ANONYMIZATION}

    def connect(self) -> bool:
        try:
            import spacy

            self._nlp = spacy.load("pt_core_news_sm")
            self._available = True
            return True
        except (ImportError, OSError):
            self._available = False
            return False

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        content = kwargs.get("content", "")
        mapa = kwargs.get("mapping", {})

        if DEBUG_ENABLED:
            logger.debug(
                "[SpacyConnector] Recebido: %d chars, mapping com %d chaves",
                len(content),
                len(mapa),
            )

        if not self._available or not self._nlp:
            if DEBUG_ENABLED:
                logger.debug("[SpacyConnector] spaCy não disponível, ignorando")
            return DocumentResult(
                original_path=file_path,
                content=content,
                metadata={
                    "connector": self.name,
                    "available": False,
                    "message": "spaCy model not available. Using regex only.",
                },
                anonymization_state=AnonymizationState.NOT_REQUESTED,
                mapping=mapa if mapa else None,
            )

        texto, spacy_mapa, stats = self._anonimizar_spacy(content, mapa)

        if DEBUG_ENABLED:
            logger.debug(
                "[SpacyConnector] Resultado: %d substituições novas, entidades: %s",
                stats.total_replacements,
                stats.categories_found,
            )

        state = (
            AnonymizationState.PROCESSED_WITH_CHANGES
            if len(spacy_mapa) > len(mapa)
            else AnonymizationState.PROCESSED_NO_CHANGES
        )

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={
                "connector": self.name,
                "available": True,
                "anonymization_stats": stats.to_dict(),
            },
            anonymization_state=state,
            mapping=spacy_mapa if spacy_mapa else None,
        )

    def can_process(self, file_path: Path) -> bool:
        return True

    def disconnect(self) -> None:
        pass

    def _anonimizar_spacy(
        self, texto: str, existing_mapa: dict[str, str]
    ) -> tuple[str, dict[str, str], AnonymizationStats]:
        mapa = existing_mapa.copy()
        stats = AnonymizationStats()

        doc = self._nlp(texto)

        if DEBUG_ENABLED:
            all_ents = [(ent.text, ent.label_) for ent in doc.ents]
            logger.debug(
                "[SpacyConnector] Entidades spaCy detectadas: %d total",
                len(all_ents),
            )
            for text, label in all_ents:
                logger.debug("[SpacyConnector]   %s [%s]", text, label)

        spacy_to_prefix = {
            "PER": "PESSOA",
            "ORG": "EMPRESA",
            "LOC": "LOCAL",
        }

        excluded_words = {
            "PESSOA", "EMPRESA", "LOCAL",
            "RG", "CPF", "CNPJ", "OAB", "EMAIL", "TELEFONE", "PROCESSO",
            "ACAO", "INDENIZACAO",
            "Vossa", "Excelencia", "Merito", "Justica", "Direito",
            "Art", "Inciso", "Paragrafo", "Alinea", "Letra",
            "Vossa Excelencia",
            "RG n.", "CPF/MF", "CNPJ sob",
            "RECLAMANTE", "RECLAMADO", "ADVOCADO",
            "EXMO", "SR", "DR",
            "JUIZ", "VARA", "FORO", "COMARCA", "REGIONAL",
            "Juizo", "Juiz", "Juiza", "Juízo", "Juíza",
            "Excelencia", "Excelência",
            "Meritissimo", "Meritíssimo",
            "Tribunal", "Desembargador", "Desembargadora",
            "Relator", "Relatora",
            "Recorrente", "Recorrido", "Recorrentes", "Recorridos",
            "Apelante", "Apelado", "Apelantes", "Apelados",
            "Requerente", "Requerido", "Requerentes", "Requeridos",
            "Impetrante", "Impetrado",
            "Exequente", "Executado", "Executada",
            "Reu", "Réu", "Re", "Ré",
            "Autor", "Autora",
            "Reclamante", "Reclamado", "Reclamantes", "Reclamados",
            "Advogado", "Advogada",
            "Procurador", "Procuradora",
            "Inventariante", "Inventariados",
            "Outorgante", "Outorgado", "Outorgantes", "Outorgados",
            "Depoente",
            "Perito", "Perita",
            "Ilustrissimo", "Ilustríssimo",
            "Doutor", "Doutora",
            "Prezado", "Prezada", "Prezados", "Prezadas",
            "Senhoria", "Senhorio",
        }

        contador = {}
        for key in mapa:
            if "_" in key:
                prefix, num = key.rsplit("_", 1)
                if prefix in spacy_to_prefix.values():
                    contador[prefix] = max(contador.get(prefix, 0), int(num))

        replacements = []
        accepted = []
        discarded = []

        for ent in doc.ents:
            if ent.label_ in spacy_to_prefix:
                prefix = spacy_to_prefix[ent.label_]
                if prefix not in contador:
                    contador[prefix] = 0

                text_to_replace = ent.text.strip()

                if (
                    text_to_replace in excluded_words
                    or text_to_replace.upper() in excluded_words
                    or text_to_replace.lower() in excluded_words
                    or text_to_replace.capitalize() in excluded_words
                    or len(text_to_replace) <= 2
                ):
                    discarded.append((text_to_replace, ent.label_, "excluded_or_short"))
                    continue

                already_replaced = False
                for existing_key, existing_value in mapa.items():
                    if (
                        text_to_replace in existing_value
                        or existing_value in text_to_replace
                    ):
                        already_replaced = True
                        break

                if already_replaced:
                    discarded.append((text_to_replace, ent.label_, "already_replaced"))
                    continue

                if len(text_to_replace) > 2:
                    contador[prefix] += 1
                    chave = f"{prefix}_{contador[prefix]:03d}"
                    mapa[chave] = text_to_replace
                    stats.total_replacements += 1
                    stats.categories_found[prefix] = (
                        stats.categories_found.get(prefix, 0) + 1
                    )
                    if prefix not in stats.entities_found:
                        stats.entities_found.append(prefix)
                    replacements.append((ent.start_char, ent.end_char, f"[{chave}]"))
                    accepted.append((text_to_replace, ent.label_, chave))

        if DEBUG_ENABLED:
            logger.debug(
                "[SpacyConnector] Aceitas: %d, Descartadas: %d",
                len(accepted),
                len(discarded),
            )
            for text, label, key in accepted:
                logger.debug(
                    "[SpacyConnector]   ACEITA: %s [%s] -> %s", text, label, key
                )
            for text, label, reason in discarded:
                logger.debug(
                    "[SpacyConnector]   DESCARTADA: %s [%s] (%s)", text, label, reason
                )

        replacements.sort(key=lambda x: x[0], reverse=True)
        for start, end, replacement in replacements:
            substituto = replacement
            if start > 0 and texto[start - 1] not in (" ", "\n", "\t", "(", "["):
                substituto = " " + substituto
            if end < len(texto) and texto[end] not in (" ", "\n", "\t", ")", "]", ".", ",", ";", ":", "!", "?"):
                substituto = substituto + " "
            texto = texto[:start] + substituto + texto[end:]

        return texto, mapa, stats
