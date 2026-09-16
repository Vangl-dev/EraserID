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
logger = logging.getLogger("eraserid.legal_context")


@dataclass
class LegalContextStats:
    """Estatísticas do reconhecimento por contexto jurídico."""

    total_replacements: int = 0
    categories_found: dict[str, int] = field(default_factory=dict)
    entities_found: list[str] = field(default_factory=list)
    patterns_matched: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "total_replacements": self.total_replacements,
            "categories_found": self.categories_found,
            "entities_found": self.entities_found,
            "patterns_matched": self.patterns_matched,
        }


# ──────────────────────────────────────────────────────────────
# Padrões de Contexto Jurídico
# ──────────────────────────────────────────────────────────────
# Cada tupla: (regex, prefixo, descrição)
# O regex captura o NOME após o título/contexto

LEGAL_CONTEXT_PATTERNS = [
    # Títulos de tratamento
    (
        r"(?:Sr|Sra|Dr|Dra|Exmo|Exma)[\. ]+\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "tratamento",
    ),
    (
        r"(?:Sr|Sra|Dr|Dra)[\. ]+\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)*)",
        "PESSOA",
        "tratamento_inicial",
    ),
    # Partes processuais
    (
        r"(?:Autor|Réu|Requerente|Requerido|Exequente|Executado|Apelante|Apelado|Recorrente|Recorrido|Impetrante|Impetrado)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "parte_processual",
    ),
    (
        r"(?:RECLAMANTE|RECLAMADO)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "reclamante_reclamado",
    ),
    (
        r"(?:Reclamante|Reclamado)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "reclamante_reclamado_lower",
    ),
    # Inventário
    (
        r"(?:Inventariante|Inventariados?)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "inventario",
    ),
    (
        r"(?:Outorgante|Outorgado|Outorgantes|Outorgados)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "outorga",
    ),
    # Testemunhas
    (
        r"(?:Testemunha|Testemunhas)\s*(?:do\s+)?(?:Autor|Réu)?\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "testemunha",
    ),
    (
        r"(?:Ouvid[oa]|depoente)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "depoente",
    ),
    # Advogados
    (
        r"(?:Advogado|Advogada|OAB)\s*(?:d[oe]?\s+)?(?:Autor|Réu|Reclamante|Reclamado)?\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "advogado",
    ),
    (
        r"(?:ADVOCADO|ADVOGADA)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "advogado_upper",
    ),
    # Representante legal
    (
        r"(?:Representante\s+Legal|Representante\s+Legal\s+da?\s+Empresa)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "representante_legal",
    ),
    (
        r"(?:Sócio|Sócia|Proprietário|Proprietária)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "sociedade",
    ),
    # Juiz
    (
        r"(?:Juiz|Juíza|Juiz\s+de\s+Direito|Juiz\s+Federal|Desembargador|Desembargadora)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "juiz",
    ),
    # Perito
    (
        r"(?:Perito|Perita|Perito\s+Judicial|Perito\s+Contábil)\s*:\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+)+)",
        "PESSOA",
        "perito",
    ),
    # Nomes após "de" em contextos jurídicos
    (
        r"(?:de|do|da|dos|das)\s+([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+){1,2})(?=\s*,|\s*\.)",
        "PESSOA",
        "nome_de",
    ),
    # Empresas após contexto
    (
        r"(?:Empresa|Sociedade|S/A|Ltda|ME|EIRELI)\s*[:]\s*([A-ZÀ-Ú][A-ZÀ-Ú\s]{2,30})",
        "EMPRESA",
        "empresa_contexto",
    ),
    (
        r"([A-ZÀ-Ú][A-ZÀ-Ú\s]{2,30}(?:S/A|Ltda|ME|EIRELI|S\.A\.|LTDA))",
        "EMPRESA",
        "empresa_razao",
    ),
    # Locais após contexto
    (
        r"(?:sede\s+em|endereço\s*:?\s*|local\s*:?\s*)\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Ú][a-zà-ú]+){0,2}(?:\s*-\s*[A-Z]{2}))",
        "LOCAL",
        "local_sede",
    ),
]


class LegalContextRecognizer:
    """Recognizer que complementa spaCy com regras de contexto jurídico.

    EsteRecognizer NÃO substitui Regex nem spaCy.
    Atua apenas como complemento, detectando entidades que
    os outros métodos não capturaram.
    """

    @property
    def name(self) -> str:
        return "LegalContextRecognizer"

    @property
    def capabilities(self) -> set[Capability]:
        return {Capability.ANONYMIZATION}

    def connect(self) -> bool:
        return True

    def can_process(self, file_path: Path) -> bool:
        return True

    def disconnect(self) -> None:
        pass

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        content = kwargs.get("content", "")
        mapa = kwargs.get("mapping", {})

        if DEBUG_ENABLED:
            logger.debug(
                "[LegalContext] Recebido: %d chars, mapping com %d chaves",
                len(content),
                len(mapa),
            )

        texto, context_mapa, stats = self._detectar_contexto(content, mapa)

        if DEBUG_ENABLED:
            logger.debug(
                "[LegalContext] Resultado: %d substituições novas, entidades: %s",
                stats.total_replacements,
                stats.categories_found,
            )
            for chave, valor in context_mapa.items():
                if chave not in mapa:
                    logger.debug("[LegalContext]   %s -> %s", chave, valor)

        state = (
            AnonymizationState.PROCESSED_WITH_CHANGES
            if stats.total_replacements > 0
            else AnonymizationState.PROCESSED_NO_CHANGES
        )

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={
                "connector": self.name,
                "anonymization_stats": stats.to_dict(),
            },
            anonymization_state=state,
            mapping=context_mapa if context_mapa else None,
        )

    def _detectar_contexto(
        self, texto: str, existing_mapa: dict[str, str]
    ) -> tuple[str, dict[str, str], LegalContextStats]:
        mapa = existing_mapa.copy()
        stats = LegalContextStats()

        # Construir conjunto de valores já substituídos
        existing_values = set(mapa.values())

        # Contadores por prefixo
        contador = {}
        for key in mapa:
            if "_" in key:
                prefix, num = key.rsplit("_", 1)
                contador[prefix] = max(contador.get(prefix, 0), int(num))

        replacements = []

        for regex_pattern, prefixo, descricao in LEGAL_CONTEXT_PATTERNS:
            regex = re.compile(regex_pattern)
            matches = regex.finditer(texto)

            for match in matches:
                # O nome está no grupo 1
                if match.lastindex and match.lastindex >= 1:
                    nome = match.group(1).strip()
                else:
                    continue

                # Validações
                if len(nome) <= 2:
                    continue

                # Pular se já foi substituído
                if nome in existing_values:
                    continue

                # Pular se é muito genérico
                if nome.upper() in {
                    "AUTOR",
                    "RÉU",
                    "REQUERENTE",
                    "REQUERIDO",
                    "EXEQUENTE",
                    "EXECUTADO",
                    "APELANTE",
                    "APELADO",
                    "RECORRENTE",
                    "RECORRIDO",
                    "IMPETRANTE",
                    "IMPESTRADO",
                }:
                    continue

                # Pular se é uma palavra comum
                palavras_comuns = {
                    "justiça",
                    "direito",
                    "processo",
                    "ação",
                    "sentença",
                    "acórdão",
                    "recurso",
                    "contrato",
                    "cláusula",
                    "artigo",
                }
                if nome.lower() in palavras_comuns:
                    continue

                # Adicionar substituição
                if prefixo not in contador:
                    contador[prefixo] = 0
                contador[prefixo] += 1

                chave = f"{prefixo}_{contador[prefixo]:03d}"
                mapa[chave] = nome
                existing_values.add(nome)

                stats.total_replacements += 1
                stats.categories_found[prefixo] = (
                    stats.categories_found.get(prefixo, 0) + 1
                )
                if prefixo not in stats.entities_found:
                    stats.entities_found.append(prefixo)
                if descricao not in stats.patterns_matched:
                    stats.patterns_matched.append(descricao)

                replacements.append((match.start(1), match.end(1), f"[{chave}]"))

                if DEBUG_ENABLED:
                    logger.debug(
                        "[LegalContext] Detectado: %s [%s] via %s -> %s",
                        nome,
                        prefixo,
                        descricao,
                        chave,
                    )

        # Aplicar substituições em ordem reversa
        replacements.sort(key=lambda x: x[0], reverse=True)
        for start, end, replacement in replacements:
            substituto = replacement
            if start > 0 and texto[start - 1] not in (" ", "\n", "\t", "(", "["):
                substituto = " " + substituto
            if end < len(texto) and texto[end] not in (" ", "\n", "\t", ")", "]", ".", ",", ";", ":", "!", "?"):
                substituto = substituto + " "
            texto = texto[:start] + substituto + texto[end:]

        return texto, mapa, stats
