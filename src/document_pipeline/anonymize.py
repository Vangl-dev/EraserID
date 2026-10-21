"""
Módulo de anonimização de dados sensíveis.

Responsabilidade exclusiva:
- Detectar e anonimizar dados pessoais
- Manter placeholders consistentes
- Preservar conteúdo jurídico e normativo

Nunca anonimizar:
- Artigos de lei
- Jurisprudência
- Tribunais
- Órgãos públicos
- Nomes de leis
- Códigos
- Números de processos
- Referências normativas
- Nomes de sistemas eletrônicos
"""

import re
from dataclasses import dataclass, field
from typing import Optional

from src.document_pipeline.utils import logger


# Endereço: só o tipo de logradouro ignora maiúsculas; o nome precisa começar com
# maiúscula, senão frases como "a rua principal tem 2 faixas" virariam endereço.
_CONNECTOR = r"(?i:de|da|do|dos|das|e)"
_CAPITALIZED = r"[A-ZÀ-Ú][A-Za-zÀ-Úà-úº'\-]*\.?"
_STREET_TYPE = (r"(?i:Rua|R\.|Avenida|Av\.|Travessa|Tv\.|Alameda|Al\.|Rodovia|Rod\.|"
                r"Praça|Pça\.|Estrada|Estr\.|Largo|Viela)")
_STREET_NAME = (rf"(?:\d{{1,2}}\s+{_CONNECTOR}\s+|{_CONNECTOR}\s+)?{_CAPITALIZED}"
                rf"(?:\s+(?:{_CAPITALIZED}|{_CONNECTOR})){{0,7}}")
_STREET_NUMBER = (r"(?:(?i:n[º°o]?\.?)\s*)?(?:\d{1,3}(?:\.\d{3})+|\d{1,5}(?:\s*[/-]\s*\d{1,4})?|"
                  r"(?i:s/n)|(?i:km)\s*\d+(?:[.,]\d+)?)")
_COMPLEMENT = (r"(?:\s*[,\-–]\s*(?i:apto?\.?|apartamento|casa|bloco|bl\.|conjunto|cj\.|sala|lote|"
               r"quadra|qd\.|andar|loja|fundos)\s*\.?\s*(?:(?i:n[º°o]?\.?)\s*)?[\w\-]*)")
_DISTRICT = (rf"(?:\s*,\s*(?:(?i:bairro)\s+)?[A-ZÀ-Ú][A-Za-zÀ-Úà-ú]+"
             rf"(?:\s+(?:[A-ZÀ-Ú][A-Za-zÀ-Úà-ú]+|{_CONNECTOR}))*)")
ADDRESS_PATTERN = re.compile(
    rf"\b{_STREET_TYPE}\s+{_STREET_NAME}\s*,?\s*{_STREET_NUMBER}{_COMPLEMENT}*{_DISTRICT}?"
)


# Termos de títulos e cabeçalhos jurídicos. Uma sequência em maiúsculas que
# contenha qualquer um deles não é nome de pessoa (OBS-7).
LEGAL_CAPS_TERMS = frozenset("""
    EXCELENTÍSSIMO EXCELENTÍSSIMA EXMO EXMA ILUSTRÍSSIMO ILMO SENHOR SENHORA DOUTOR DOUTORA
    JUIZ JUÍZA JUÍZO DESEMBARGADOR DESEMBARGADORA MINISTRO MINISTRA RELATOR RELATORA
    TRIBUNAL JUSTIÇA COMARCA FORO VARA CÂMARA TURMA SEÇÃO REGIONAL ESTADO FEDERAL
    TRABALHO TRABALHISTA PODER JUDICIÁRIO MINISTÉRIO PÚBLICO DEFENSORIA PROCURADORIA
    CÍVEL CÍVEIS CRIMINAL FAMÍLIA SUCESSÕES FAZENDA ÓRFÃOS EXECUÇÕES
    AÇÃO AÇÕES COBRANÇA INDENIZAÇÃO DANOS MORAIS MATERIAIS REPARAÇÃO RESCISÃO
    EXECUÇÃO TÍTULO EXTRAJUDICIAL MONITÓRIA DESPEJO ALIMENTOS DIVÓRCIO INVENTÁRIO
    USUCAPIÃO RECLAMAÇÃO MANDADO SEGURANÇA HABEAS CORPUS DATA
    PETIÇÃO INICIAL CONTESTAÇÃO RÉPLICA RECURSO APELAÇÃO AGRAVO EMBARGOS
    SENTENÇA ACÓRDÃO DECISÃO DESPACHO CERTIDÃO INTIMAÇÃO CITAÇÃO NOTIFICAÇÃO
    PROCURAÇÃO SUBSTABELECIMENTO CONTRATO ADITIVO DISTRATO ESCRITURA MATRÍCULA
    PRESTAÇÃO SERVIÇOS COMPRA VENDA LOCAÇÃO FORNECIMENTO
    FATOS DIREITO DIREITOS PEDIDO PEDIDOS PROVAS MÉRITO PRELIMINAR PRELIMINARES
    TUTELA URGÊNCIA EVIDÊNCIA ANTECIPADA LIMINAR GRATUIDADE CAUSA VALOR CUSTAS
    HONORÁRIOS DEMONSTRATIVO DÉBITO CÁLCULO PLANILHA PARTES QUALIFICAÇÃO
    REQUERENTE REQUERIDO REQUERIDA AUTOR AUTORA RÉU RÉ RECLAMANTE RECLAMADA RECLAMADO
    EXEQUENTE EXECUTADO EXECUTADA APELANTE APELADO APELADA AGRAVANTE AGRAVADO
    JUDICIA EXTRA CLÁUSULA CLÁUSULAS ANEXO OBJETO
""".split())


class AnonymizationError(Exception):
    """Erro durante a anonimização."""


@dataclass
class AnonymizationResult:
    """Resultado da anonimização."""
    content: str
    stats: dict = field(default_factory=dict)
    placeholders: dict = field(default_factory=dict)


class Anonymizer:
    """Anonimizador de dados sensíveis em Markdown."""

    PROTECTED_PATTERNS = [
        r"Art\.\s*\d+",
        r"Artigo\s+\d+",
        r"§\s*\d+",
        r"inciso\s+[IVX]+",
        r"alínea\s+[a-z]",
        r"Decreto\s+nº?\s*[\d./-]+",
        r"Lei\s+nº?\s*[\d./-]+",
        r"Portaria\s+nº?\s*[\d./-]+",
        r"Resolução\s+nº?\s*[\d./-]+",
        r"(?:STF|STJ|TST|TJ[A-Z]{0,2})",
        r"Justiça\s+(?:Federal|Estadual|do\s+Trabalho)",
        r"Tribunal\s+(?:de\s+Justiça|Superior|Regional)",
        r"(?:PJe|e-SAJ|PROJUDI)",
        r"processo\s+nº?\s*[\d.-]+",
        r"Processo\s+nº?\s*[\d.-]+",
        r"\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}",
        r"TRIBUNAL\s+DE\s+JUSTIÇA\s+DO\s+ESTADO\s+DE\s+SÃO\s+PAULO",
        r"COMARCA\s+DE\s+SÃO\s+PAULO",
        r"FORO\s+REGIONAL[^\n]*",
        r"\d+ª\s+VARA[^\n]*",
        r"FAVOR\s+MENCIONAR[^\n]*",
        r"DOCUMENTO\s+ASSINADO\s+DIGITALMENTE[^\n]*",
    ]

    def __init__(self, mapping: Optional[dict[str, str]] = None) -> None:
        """Inicializa o anonimizador.

        Args:
            mapping: Substituições já feitas (original -> placeholder), por
                exemplo pela tarja do PDF. A numeração continua a partir delas.
        """
        self._counters: dict[str, int] = {}
        self._mapping: dict[str, str] = dict(mapping or {})
        self._protected_ranges: list[tuple[int, int]] = []
        for placeholder in self._mapping.values():
            match = re.fullmatch(r"\[([A-Z]+)_(\d+)\]", placeholder)
            if match:
                prefix, number = match.group(1), int(match.group(2))
                self._counters[prefix] = max(self._counters.get(prefix, 0), number)

    @property
    def mapping(self) -> dict[str, str]:
        """Substituições feitas até agora (original -> placeholder)."""
        return dict(self._mapping)

    def _get_counter(self, prefix: str) -> int:
        """Retorna e incrementa o contador para um tipo de placeholder."""
        if prefix not in self._counters:
            self._counters[prefix] = 0
        self._counters[prefix] += 1
        return self._counters[prefix]

    def _create_placeholder(self, prefix: str, original: str) -> str:
        """Cria um placeholder único para um dado sensível."""
        if original in self._mapping:
            return self._mapping[original]

        count = self._get_counter(prefix)
        placeholder = f"[{prefix}_{count:03d}]"
        self._mapping[original] = placeholder
        return placeholder

    def _find_protected_ranges(self, text: str) -> list[tuple[int, int]]:
        """Encontra trechos protegidos que não devem ser anonimizados."""
        ranges = []
        for pattern in self.PROTECTED_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                ranges.append((match.start(), match.end()))
        return sorted(ranges, key=lambda x: x[0])

    def _is_in_protected_range(self, pos: int) -> bool:
        """Verifica se uma posição está em um trecho protegido."""
        for start, end in self._protected_ranges:
            if start <= pos < end:
                return True
        return False

    # Documentos identificados pelo rótulo. Rodam antes do CPF: a CNH tem 11
    # dígitos e seria confundida com CPF. Sem rótulo, placa e CNH são ambíguas
    # (ex.: "CPC-2015"), por isso só o número após o rótulo é substituído.
    _NUMBER_LABEL = r"(?:\s*(?:n[º°o.]*|sob\s+o\s+n[º°o.]*|registro)\s*)?\s*[:\-]?\s*"
    LABELED_DOCUMENTS = [
        ("PLACA", re.compile(r"\bplaca" + _NUMBER_LABEL + r"(?P<value>[A-Z]{3}-?\d[A-Z0-9]\d{2})\b",
                             re.IGNORECASE)),
        ("PIS", re.compile(r"\b(?:PIS(?:/PASEP)?|PASEP|NIT)" + _NUMBER_LABEL
                           + r"(?P<value>\d{3}\.?\d{5}\.?\d{2}-?\d)(?!\d)")),
        ("CNH", re.compile(r"\bCNH" + _NUMBER_LABEL + r"(?P<value>\d{9,11})(?!\d)")),
    ]
    # OAB: sigla, seccional opcional e número com ou sem ponto de milhar, inclusive
    # quando separados por "sob o nº" ou com a seccional depois ("123.456/SP").
    OAB_PATTERN = re.compile(
        r"\bOAB\s*[/\-]?\s*(?:[A-Z]{2}\b)?[ \t,:]*(?:sob\s+(?:o\s+)?)?(?:n[º°o.]*|número)?[ \t:]*"
        r"(?P<value>\d{1,3}(?:\.\d{3})+|\d{3,6})(?:\s*[/\-]\s*[A-Z]{2}\b)?(?![\d.,]\d)"
    )

    def _anonymize_labeled_documents(self, text: str) -> str:
        """Anonimiza OAB, placa, PIS/NIT/PASEP e CNH.

        Na OAB, o trecho inteiro ("OAB/SP sob o nº 123.456") vira placeholder;
        nos demais, só o número (o rótulo ajuda a leitura da IA).
        """
        def replace_whole(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("OAB", match.group(0))

        text = self.OAB_PATTERN.sub(replace_whole, text)

        for prefix, pattern in self.LABELED_DOCUMENTS:
            def replace_value(match: re.Match, prefix: str = prefix) -> str:
                if self._is_in_protected_range(match.start()):
                    return match.group(0)
                value = match.group("value")
                start = match.start("value") - match.start()
                placeholder = self._create_placeholder(prefix, value)
                whole = match.group(0)
                return whole[:start] + placeholder + whole[start + len(value):]

            self._protected_ranges = self._find_protected_ranges(text)
            text = pattern.sub(replace_value, text)
        return text

    def _anonymize_cpf(self, text: str) -> str:
        """Anonimiza CPFs."""
        pattern = r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}"

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("CPF", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_cnpj(self, text: str) -> str:
        """Anonimiza CNPJs."""
        pattern = r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}"

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("CNPJ", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_rg(self, text: str) -> str:
        """Anonimiza RGs (exclui números de processo)."""
        pattern = r"(?<!\d)\d{1,2}\.?\d{3}\.?\d{3}-?[\dXx](?!\d)"

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            value = match.group(0)
            if re.search(r"\d{4}\.\d{2}\.\d", value):
                return value
            return self._create_placeholder("RG", value)

        return re.sub(pattern, replace, text)

    def _anonymize_phone(self, text: str) -> str:
        """Anonimiza telefones."""
        patterns = [
            r"\(\d{2}\)\s*\d{4,5}-?\d{4}",
            r"\d{2}\s*\d{4,5}-?\d{4}",
            r"\d{4,5}-\d{4}",
        ]

        combined = "|".join(f"({p})" for p in patterns)

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            phone = match.group(0)
            if len(re.sub(r"\D", "", phone)) >= 8:
                return self._create_placeholder("TELEFONE", phone)
            return phone

        return re.sub(combined, replace, text)

    def _anonymize_email(self, text: str) -> str:
        """Anonimiza emails."""
        pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("EMAIL", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_cep(self, text: str) -> str:
        """Anonimiza CEPs."""
        pattern = r"\d{5}-?\d{3}"

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("CEP", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_conta(self, text: str) -> str:
        """Anonimiza números de contas bancárias (formato: dígitos-hífen-dígitos)."""
        pattern = r"(?<!\d)\d{5,9}-\d{1,2}(?!\d)(?!\.\d)"

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("CONTA", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_address(self, text: str) -> str:
        """Anonimiza endereços: logradouro, número (ou s/n, km), complementos e bairro."""
        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("ENDERECO", match.group(0))

        return ADDRESS_PATTERN.sub(replace, text)

    def _anonymize_names(self, text: str) -> str:
        """Anonimiza nomes de pessoas.

        Combina três estratégias:
        1. Nome precedido por título honorífico (Sr., Sra., Dr., etc.)
        2. Nome precedido por rótulo processual (Requerente:, Requerido:, pai, mãe...)
        3. Nomes totalmente em maiúsculas (2+ palavras), excluídos cabeçalhos protegidos

        O mesmo nome recebe sempre o mesmo placeholder (canonicalização por
        nome em maiúsculas, ignorando títulos honoríficos).
        """
        # Só rótulo e partículas ignoram maiúsculas: cada palavra do nome precisa
        # começar com maiúscula, senão "O autor pede tutela" viraria nome (OBS-4).
        name_token = r"[A-ZÀ-Ú][A-Za-zÀ-Úà-ú]+"
        connector = r"(?i:de|da|do|dos|das|e|von|van)"
        name_group = rf"(?P<name>{name_token}(?:[ \t]+(?:{name_token}|{connector})){{1,}})"

        honorific = (
            r"(?i:Sr\.|Sra\.|Sr\(a\)\.|Dr\.|Dra\.|Dr\(a\)\.|"
            r"Exmo\(a\)\.?[ \t]+Sr\(a\)\.?|Ilmo\(a\)\.?[ \t]+Sr\(a\)\.?)"
        )
        labels = (
            r"(?i:Requerente|Requerido|Autor|Réu|Ré|Exequente|Executado|"
            r"Agravante|Agravado|Recorrente|Recorrido|Interessado|Testemunha|pai|mãe)"
        )
        all_caps = r"(?P<name>[A-ZÀ-Ú]{2,}(?:[ \t]+[A-ZÀ-Ú]{2,}){2,})"

        patterns = [
            rf"{honorific}[ \t]+{name_group}",
            rf"\b{labels}\b[ \t]*:?[ \t]*{name_group}",
            all_caps,
        ]

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            name = match.group("name")
            canonical = re.sub(r"\s+", " ", name).upper().strip()
            placeholder = self._create_placeholder("PESSOA", canonical)
            return match.group(0).replace(name, placeholder, 1)

        def replace_caps(match: re.Match) -> str:
            if LEGAL_CAPS_TERMS.intersection(match.group("name").split()):
                return match.group(0)  # título ou cabeçalho jurídico
            return replace(match)

        for pattern in patterns:
            self._protected_ranges = self._find_protected_ranges(text)
            text = re.sub(pattern, replace_caps if pattern == all_caps else replace, text)

        return text

    def anonymize(self, text: str) -> AnonymizationResult:
        """Anonimiza dados sensíveis no texto.

        Args:
            text: Texto Markdown a anonimizar.

        Returns:
            AnonymizationResult com o texto anonimizado e estatísticas.
        """
        if not text:
            return AnonymizationResult(content="", stats={"total": 0})

        logger.info("Iniciando anonimização (%d caracteres)", len(text))

        self._protected_ranges = self._find_protected_ranges(text)

        result = text
        stats = {}

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_labeled_documents(result)
        for prefix in ("OAB", "PLACA", "PIS", "CNH"):
            stats[prefix.lower()] = self._counters.get(prefix, 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_cpf(result)
        stats["cpf"] = self._counters.get("CPF", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_cnpj(result)
        stats["cnpj"] = self._counters.get("CNPJ", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_email(result)
        stats["email"] = self._counters.get("EMAIL", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_phone(result)
        stats["telefone"] = self._counters.get("TELEFONE", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_conta(result)
        stats["conta"] = self._counters.get("CONTA", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_rg(result)
        stats["rg"] = self._counters.get("RG", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_cep(result)
        stats["cep"] = self._counters.get("CEP", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_address(result)
        stats["endereco"] = self._counters.get("ENDERECO", 0)

        self._protected_ranges = self._find_protected_ranges(result)
        result = self._anonymize_names(result)
        stats["pessoa"] = self._counters.get("PESSOA", 0)

        stats["total"] = sum(stats.values())

        logger.info(
            "Anonimização concluída: %d dados sensíveis encontrados",
            stats["total"],
        )
        logger.debug("Estatísticas: %s", stats)

        return AnonymizationResult(
            content=result,
            stats=stats,
            placeholders=dict(self._mapping),
        )


def anonymize_markdown(
    text: str, mapping: Optional[dict[str, str]] = None
) -> AnonymizationResult:
    """Função de conveniência para anonimizar Markdown.

    Args:
        text: Conteúdo Markdown a anonimizar.
        mapping: Substituições já feitas (original -> placeholder), mantidas
            e continuadas nesta passada.

    Returns:
        AnonymizationResult com o texto anonimizado e estatísticas.
    """
    anonymizer = Anonymizer(mapping)
    return anonymizer.anonymize(text)


def restore_placeholders(text: str, mapping: Optional[dict[str, str]]) -> str:
    """Troca os placeholders de volta pelos dados originais (uso local).

    Nomes voltam na forma canônica em maiúsculas usada no mapeamento.
    """
    if not mapping:
        return text
    by_placeholder = {placeholder: original for original, placeholder in mapping.items()}
    # Um original pode conter outro placeholder (ex.: endereço com [CEP_001]).
    for _ in range(3):
        restored = re.sub(
            r"\[[A-Z]+_\d+\]",
            lambda match: by_placeholder.get(match.group(0), match.group(0)),
            text,
        )
        if restored == text:
            break
        text = restored
    return text
