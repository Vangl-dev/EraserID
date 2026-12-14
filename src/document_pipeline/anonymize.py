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

from src.document_pipeline.first_names import (
    FIRST_NAMES,
    NOT_PERSON_CONTEXT,
    NOT_PERSON_PHRASES,
)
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
    LTDA LTDA. EIRELI EPP S/A S.A. SA CIA CIA. COMPANHIA BANCO
    REGIME CONVIVÊNCIA REGULAMENTAÇÃO GUARDA VISITAS VISITA PATERNO PATERNA MATERNO MATERNA
    OFERTA ACOLHIMENTO PARCIAL PRETENSÃO INSURGÊNCIA NECESSIDADE DILAÇÃO PROBATÓRIA
    ANULADA OFÍCIO PREJUDICADO PROVIMENTO INSTRUMENTO CONCORDÂNCIA FAVOR PRESERVAÇÃO
    VÍNCULO FIXADO FIXADA CONTRA DERAM NEGARAM RECURSAL PODER FAMILIAR
""".split())

# Terminações de palavras comuns que não aparecem em nomes de pessoa (ANON-009).
# "CONCEIÇÃO" e "ASSUNÇÃO" não terminam em "AÇÃO" e continuam valendo.
NOT_NAME_SUFFIX = re.compile(
    r"(MENTOS?|[ÊÂ]NCIAS?|IDADES?|AÇÃO|AÇÕES|ÓRI[AO]S?|ATIV[AO]S?|[ÍÁ]VEIS|[ÍÁ]VEL|ISMO)$")

# Palavras com maiúscula no início da frase que não fazem parte do nome.
SENTENCE_STARTERS = frozenset("""
    A O AS OS E EM NO NA NOS NAS AO AOS À ÀS DA DO PELA PELO PARA POR QUE
    REQUER CONFORME SEGUNDO SENDO ONDE COMO QUANDO TAMBÉM ASSIM ENTÃO
""".split())

# Papel processual de quem aparece após o rótulo: vira o nome do placeholder
# ("[REQUERENTE_001]"), para a IA saber quem é quem sem saber o nome (etapa 6).
ROLE_BY_LABEL = {
    "requerente": "REQUERENTE", "requerido": "REQUERIDO", "requerida": "REQUERIDO",
    "autor": "AUTOR", "autora": "AUTOR", "réu": "REU", "ré": "REU",
    "exequente": "EXEQUENTE", "executado": "EXECUTADO", "executada": "EXECUTADO",
    "agravante": "AGRAVANTE", "agravado": "AGRAVADO", "agravada": "AGRAVADO",
    "recorrente": "RECORRENTE", "recorrido": "RECORRIDO", "recorrida": "RECORRIDO",
    "reclamante": "RECLAMANTE", "reclamado": "RECLAMADO", "reclamada": "RECLAMADO",
    "interessado": "INTERESSADO", "interessada": "INTERESSADO", "testemunha": "TESTEMUNHA",
    "inventariante": "INVENTARIANTE", "outorgante": "OUTORGANTE",
    "outorgado": "OUTORGADO", "outorgada": "OUTORGADO",
    # Parentesco e sucessões: o nome é detectado, sem papel processual (ANON-011).
    **{label: None for label in (
        "pai", "mãe", "avó", "avô", "tia", "tio", "genitor", "genitora", "cônjuge",
        "companheiro", "companheira", "esposa", "marido", "herdeiro", "herdeira",
        "falecido", "falecida", "falecimento de", "neto", "neta", "sobrinho", "sobrinha",
        "irmão", "irmã", "filho", "filha", "enteado", "enteada", "madrasta", "padrasto",
        "curador", "curadora", "tutor", "tutora", "menor",
    )},
}
PERSON_PREFIXES = frozenset({"PESSOA", "ADVOGADO"} | {r for r in ROLE_BY_LABEL.values() if r})
# Todos os tipos de placeholder que o app gera (para consertar os que o MinerU deforma).
PLACEHOLDER_PREFIXES = PERSON_PREFIXES | {
    "CPF", "CNPJ", "RG", "EMAIL", "PERFIL", "TELEFONE", "CEP", "ENDERECO", "CONTA", "OAB",
    "PLACA", "PIS", "CNH", "EMPRESA", "OCULTO", "IMAGEM",
}
_LABELS_RE = "(?i:" + "|".join(sorted(ROLE_BY_LABEL, key=len, reverse=True)) + ")"


def is_person_placeholder(placeholder: str) -> bool:
    match = re.fullmatch(r"\[([A-Z]+)_\d+\]", placeholder)
    return bool(match) and match.group(1) in PERSON_PREFIXES


# Após o nome, indicam a qualificação de uma parte ("FULANO, brasileiro, casado").
_QUALIFIERS = (r"(?i:brasileir[oa]s?|portugues[a]?|estrangeir[oa]|naturalizad[oa]|solteir[oa]|"
               r"casad[oa]|divorciad[oa]|viúv[oa]|separad[oa]|nascid[oa]|inscrit[oa]|portador[a]?|"
               r"residente|domiciliad[oa]|empresári[oa]|aposentad[oa]|menor|maior)\b")
_CONNECTORS = {"de", "da", "do", "dos", "das", "e", "von", "van"}
_FIRST_NAME_RE = "(?i:" + "|".join(sorted(FIRST_NAMES, key=len, reverse=True)) + ")"
_HONORIFIC_RE = r"(?i:Sr\.|Sra\.|Srta\.|Dr\.|Dra\.|Dona|Senhor|Senhora)"
COMPANY_PATTERN = re.compile(
    r"(?P<name>(?:[A-ZÀ-Ú][\wÀ-Úà-ú&'\-]*\.?[ \t]+(?:(?i:de|da|do|dos|das|e)[ \t]+)?){1,6})"
    r"(?P<suffix>(?i:ltda)\.?|S\.[ \t]?A\.|S/A\b|EIRELI\b|EPP\b|ME\b)"
)


# Fronteira dos números de documento: não podem estar grudados em letra ou dígito
# ASCII. Sem isso, 11 dígitos dentro de um protocolo ("WJMJ12345678901") ou do
# número do processo sem pontuação viravam CPF (REAL-1). "nº123..." continua valendo.
NUM_START = r"(?<![0-9A-Za-z])"
NUM_END = r"(?![0-9A-Za-z])"
# 11 dígitos seguidos de "-D" ou ".D" são bloco de linha digitável ("98765432101-8",
# guia DARE), não CPF: no CPF o hífen vem antes dos 2 últimos dígitos (REAL-2).
CPF_PATTERN = NUM_START + r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}" + NUM_END + r"(?![-.]\d)"
CNPJ_PATTERN = NUM_START + r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}" + NUM_END
RG_PATTERN = NUM_START + r"\d{1,2}\.?\d{3}\.?\d{3}-?[\dXx]" + NUM_END
CEP_PATTERN = NUM_START + r"\d{5}-?\d{3}" + NUM_END
CONTA_PATTERN = NUM_START + r"\d{5,9}-\d{1,2}" + NUM_END + r"(?!\.\d)"
PHONE_PATTERNS = [NUM_START + p + NUM_END + r"(?![-.]\d)" for p in (
    r"\(\d{2}\)\s*\d{4,5}-?\d{4}", r"\d{2}\s*\d{4,5}-?\d{4}", r"\d{4,5}-\d{4}")]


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
        # Número de processo com espaços inseridos pelo OCR ou sem pontuação (DECISION-016).
        r"\d{7}\s*-\s*\d{2}\s*\.\s*\d{4}\s*\.\s*\d\s*\.\s*\d{2}\s*\.\s*\d{4}",
        r"(?<!\d)\d{20}(?!\d)",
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
        self._roles: dict[str, str] = {}  # nome canônico -> papel processual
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
        pattern = CPF_PATTERN

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("CPF", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_cnpj(self, text: str) -> str:
        """Anonimiza CNPJs."""
        pattern = CNPJ_PATTERN

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("CNPJ", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_rg(self, text: str) -> str:
        """Anonimiza RGs (exclui números de processo)."""
        pattern = RG_PATTERN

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
        patterns = PHONE_PATTERNS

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

    PROFILE_PATTERN = re.compile(r"(?<![\w.@])@[A-Za-z0-9_](?:[A-Za-z0-9_.]{1,28}[A-Za-z0-9_])(?![\w@])")

    def _anonymize_profiles(self, text: str) -> str:
        """Perfis de rede social ("@usuario"), depois dos e-mails (ANON-010)."""
        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("PERFIL", match.group(0))

        return self.PROFILE_PATTERN.sub(replace, text)

    def _anonymize_cep(self, text: str) -> str:
        """Anonimiza CEPs."""
        pattern = CEP_PATTERN

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return self._create_placeholder("CEP", match.group(0))

        return re.sub(pattern, replace, text)

    def _anonymize_conta(self, text: str) -> str:
        """Anonimiza números de contas bancárias (formato: dígitos-hífen-dígitos)."""
        pattern = CONTA_PATTERN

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
        """Anonimiza nomes de pessoas, só com regras.

        Estratégias, nesta ordem:
        1. Nome após tratamento (Sr., Sra., Dr., Dra.)
        2. Nome após rótulo processual (Requerente:, Réu, Testemunha, mãe...)
        3. Nome na qualificação das partes ("FULANO, brasileiro, casado")
        4. Nome que começa com prenome conhecido (``first_names.py``)
        5. Empresa que contém nome de pessoa do documento (ANON-007)
        6. Nomes totalmente em maiúsculas (3+ palavras), exceto títulos jurídicos
        7. Propagação: todas as ocorrências de cada nome, também "Prenome
           Sobrenome" e "Sra. Sobrenome"

        O mesmo nome recebe sempre o mesmo placeholder (forma canônica em
        maiúsculas).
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
        labels = _LABELS_RE
        qualification = (rf"(?P<name>{name_token}(?:[ \t]+(?:{name_token}|{connector})){{1,6}})"
                         rf"(?=,[ \t]*{_QUALIFIERS})")
        first_name = (rf"(?<![\wÀ-ú])(?P<name>(?=[A-ZÀ-Ú]){_FIRST_NAME_RE}"
                      rf"(?:[ \t]+(?:{connector}[ \t]+)?{name_token}){{1,5}})(?![\wÀ-ú])")
        all_caps = r"(?P<name>[A-ZÀ-Ú]{2,}(?:[ \t]+[A-ZÀ-Ú]{2,}){2,})"

        def substitute(match: re.Match, name_start: int, name_end: int) -> str:
            name = match.string[name_start:name_end]
            canonical = re.sub(r"\s+", " ", name).upper().strip()
            placeholder = self._person_placeholder(canonical)
            whole = match.group(0)
            offset = name_start - match.start()
            return whole[:offset] + placeholder + whole[offset + len(name):]

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            return substitute(match, match.start("name"), match.end("name"))

        def replace_trimmed(match: re.Match) -> str:
            """Descarta palavras de início de frase ou de título antes do nome."""
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            words = list(re.finditer(r"\S+", match.group("name")))
            while words and (words[0].group().upper() in SENTENCE_STARTERS
                             or words[0].group().upper() in LEGAL_CAPS_TERMS
                             or words[0].group().lower() in _CONNECTORS):
                words.pop(0)
            if len([w for w in words if w.group().lower() not in _CONNECTORS]) < 2:
                return match.group(0)
            if LEGAL_CAPS_TERMS.intersection(w.group().upper() for w in words):
                return match.group(0)
            base = match.start("name")
            return substitute(match, base + words[0].start(), base + words[-1].end())

        def replace_first_name(match: re.Match) -> str:
            name = match.group("name")
            canonical = " ".join(name.split()).upper()
            # Só a palavra anterior importa: olhar o texto inteiro seria quadrático.
            before = re.search(r"(\S+)\s*$", match.string[max(0, match.start() - 40):match.start()])
            if (before and before.group(1).upper() in NOT_PERSON_CONTEXT
                    or any(canonical.startswith(phrase) for phrase in NOT_PERSON_PHRASES)
                    or LEGAL_CAPS_TERMS.intersection(canonical.split())):
                return match.group(0)
            return replace(match)

        def replace_caps(match: re.Match) -> str:
            words = match.group("name").split()
            if LEGAL_CAPS_TERMS.intersection(words) or any(NOT_NAME_SUFFIX.search(w) for w in words):
                return match.group(0)  # título ou trecho jurídico em maiúsculas
            return replace(match)

        self._collect_roles(text, name_group)
        steps = [
            (rf"{honorific}[ \t]+{name_group}", replace),
            (rf"\b{labels}\b[ \t]*:?[ \t]*{name_group}", replace),
            (qualification, replace_trimmed),
            (first_name, replace_first_name),
        ]
        for pattern, replacer in steps:
            self._protected_ranges = self._find_protected_ranges(text)
            text = re.sub(pattern, replacer, text)

        text = self._anonymize_companies(text)
        self._protected_ranges = self._find_protected_ranges(text)
        text = re.sub(all_caps, replace_caps, text)
        return self._propagate_names(text)

    def _collect_roles(self, text: str, name_group: str) -> None:
        """Papel de cada pessoa, antes das substituições: rótulo processual ou OAB."""
        def canonical(name: str) -> str:
            return re.sub(r"\s+", " ", name).upper().strip()

        for match in re.finditer(rf"\b(?P<label>{_LABELS_RE})\b[ \t]*:?[ \t]*{name_group}", text):
            role = ROLE_BY_LABEL.get(match.group("label").lower())
            if role:
                self._roles.setdefault(canonical(match.group("name")), role)
        lawyer = rf"{name_group}(?=[ \t]*,?[ \t]*(?:\[OAB_\d+\]|OAB\b|(?i:advogad[oa]\b)))"
        for match in re.finditer(lawyer, text):
            self._roles.setdefault(canonical(match.group("name")), "ADVOGADO")

    def _person_placeholder(self, canonical: str) -> str:
        """Placeholder de uma pessoa, reaproveitado se for forma curta de nome conhecido.

        "MARIANA FERREIRA" é a mesma pessoa que "MARIANA SOUZA FERREIRA": mesmo
        prenome, mesmo último sobrenome e palavras contidas no nome completo.
        """
        if canonical not in self._mapping:
            core = [word for word in canonical.split() if word.lower() not in _CONNECTORS]
            for original, placeholder in self._mapping.items():
                if not is_person_placeholder(placeholder):
                    continue
                known = [word for word in original.split() if word.lower() not in _CONNECTORS]
                if (len(known) > len(core) >= 2 and known[0] == core[0]
                        and known[-1] == core[-1] and set(core) <= set(known)):
                    self._mapping[canonical] = placeholder
                    break
        return self._create_placeholder(self._roles.get(canonical, "PESSOA"), canonical)

    def _known_name_words(self) -> set[str]:
        return {
            word
            for original, placeholder in self._mapping.items()
            if is_person_placeholder(placeholder)
            for word in original.split()
            if word.lower() not in _CONNECTORS and len(word) >= 3
        }

    def _anonymize_companies(self, text: str) -> str:
        """Anonimiza empresas cujo nome contém nome de pessoa (ANON-007)."""
        person_words = self._known_name_words() | FIRST_NAMES

        def replace(match: re.Match) -> str:
            if self._is_in_protected_range(match.start()):
                return match.group(0)
            words = {word.strip(".").upper() for word in match.group("name").split()}
            if not words & person_words:
                return match.group(0)
            return self._create_placeholder("EMPRESA", match.group(0).strip())

        self._protected_ranges = self._find_protected_ranges(text)
        return COMPANY_PATTERN.sub(replace, text)

    def _propagate_names(self, text: str) -> str:
        """Substitui todas as ocorrências de cada nome já detectado.

        Também "Prenome Sobrenome" (nomes de 3+ palavras) e o sobrenome após
        tratamento ("Sra. Ferreira"). As variantes entram no mapeamento com o
        mesmo placeholder, para que a tarja do PDF também as encontre.
        """
        people = sorted(
            ((original, placeholder) for original, placeholder in self._mapping.items()
             if is_person_placeholder(placeholder)),
            key=lambda item: -len(item[0]),
        )
        for original, placeholder in people:
            words = original.split()
            core = [word for word in words if word.lower() not in _CONNECTORS]
            variants = [words]
            if len(core) >= 3:
                variants.append([core[0], core[-1]])
            for variant in variants:
                pattern = re.compile(
                    r"(?<![\wÀ-ú])" + r"\s+".join(map(re.escape, variant)) + r"(?![\wÀ-ú])",
                    re.IGNORECASE,
                )
                text, count = pattern.subn(placeholder, text)
                if count and variant is not words:
                    self._mapping.setdefault(" ".join(variant), placeholder)

            if len(core) >= 2:
                surname = re.compile(
                    rf"(?P<title>{_HONORIFIC_RE}[ \t]+){re.escape(core[-1])}(?![\wÀ-ú])",
                    re.IGNORECASE,
                )
                text, count = surname.subn(lambda m: m.group("title") + placeholder, text)
                if count:
                    self._mapping.setdefault(core[-1], placeholder)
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
        result = self._anonymize_profiles(result)
        stats["perfil"] = self._counters.get("PERFIL", 0)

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
        stats["pessoa"] = sum(self._counters.get(prefix, 0) for prefix in PERSON_PREFIXES)
        stats["empresa"] = self._counters.get("EMPRESA", 0)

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
    # Variantes de um nome ("MARIANA FERREIRA") usam o mesmo placeholder; vale a
    # primeira forma registrada, o nome completo.
    by_placeholder: dict[str, str] = {}
    for original, placeholder in mapping.items():
        by_placeholder.setdefault(placeholder, original)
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
