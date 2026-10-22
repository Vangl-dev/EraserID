"""
Revisão humana antes do envio ao MinerU (etapa 5).

Responsabilidade exclusiva:
- Montar o pedido de revisão: PDF tarjado, resumo, suspeitas, páginas com imagem
- Encontrar "possíveis nomes não confirmados" no PDF já tarjado
- Representar a decisão do usuário (aprovar, cancelar, tarjar nomes e áreas)

A revisão é a rede de segurança das regras: nome raro, assinatura, carimbo.
O ``MinerUEngine`` não envia nada sem uma decisão aprovada.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Callable

import fitz

from src.document_pipeline.anonymize import LEGAL_CAPS_TERMS, SENTENCE_STARTERS
from src.document_pipeline.first_names import NOT_PERSON_CONTEXT
from src.document_pipeline.redact import RedactionError

if TYPE_CHECKING:
    from src.document_pipeline.redact import RedactionResult


class ReviewRequiredError(RedactionError):
    """Tentativa de envio sem revisão: nenhum caminho pode pular a revisão."""


class ReviewCancelled(RedactionError):
    """O usuário cancelou na revisão: nada foi enviado."""

_CONNECTORS = {"de", "da", "do", "dos", "das", "e"}
_WORD = r"(?:[A-ZÀ-Ú][a-zà-ú]+|[A-ZÀ-Ú]{2,})"
CANDIDATE_PATTERN = re.compile(
    rf"(?<![\w\[])({_WORD}(?:[ \t]+(?:(?i:de|da|do|dos|das|e)[ \t]+)?{_WORD}){{1,5}})(?![\w\]])"
)

# Palavras com maiúscula que não indicam nome de pessoa: datas, lugares,
# normas e instituições. Somam-se aos termos jurídicos de ``anonymize.py``.
REVIEW_IGNORED_WORDS = frozenset("""
    JANEIRO FEVEREIRO MARÇO ABRIL MAIO JUNHO JULHO AGOSTO SETEMBRO OUTUBRO NOVEMBRO DEZEMBRO
    SEGUNDA TERÇA QUARTA QUINTA SEXTA SÁBADO DOMINGO FEIRA
    SÃO SANTA SANTO RIO BRASIL BRASÍLIA NACIONAL REPÚBLICA FEDERATIVA CONSTITUIÇÃO
    CÓDIGO CIVIL PENAL PROCESSO PROCESSUAL CONSUMIDOR LEI LEIS DECRETO PORTARIA RESOLUÇÃO
    SUPREMO SUPERIOR CONSELHO MUNICIPAL ESTADUAL PREFEITURA SECRETARIA RECEITA
    DIANTE TERMOS EXPOSTO ARTIGO INCISO PARÁGRAFO CAPUT ALÍNEA SÚMULA TEMA
    MINAS GERAIS MATO GROSSO ESPÍRITO PARANÁ BAHIA PERNAMBUCO CEARÁ GOIÁS AMAZONAS
    CATARINA GRANDE NORTE SUL PARÁ ALAGOAS SERGIPE PIAUÍ MARANHÃO TOCANTINS RONDÔNIA
    RORAIMA AMAPÁ ACRE PARAÍBA HORIZONTE PORTO ALEGRE CURITIBA FLORIANÓPOLIS SALVADOR
    RECIFE FORTALEZA BELÉM MANAUS GOIÂNIA VITÓRIA CAMPINAS JARDIM VILA CENTRO BAIRRO
    CPF CNPJ RG OAB CEP CNH PIS NIT PARCELA PARCELAS VENCIMENTO DEVEDOR CREDOR SITUAÇÃO
    TOTAL SUBTOTAL SALDO DATA NOME ENDEREÇO TELEFONE EMAIL E-MAIL DESCRIÇÃO QUANTIDADE
    ITEM DOCUMENTO NÚMERO REFERÊNCIA OBSERVAÇÃO OBSERVAÇÕES
""".split())


@dataclass(frozen=True)
class NameCandidate:
    """Possível nome que nenhuma regra classificou."""

    text: str
    pages: tuple[int, ...]  # 1-based


@dataclass(frozen=True)
class ManualArea:
    """Área desenhada pelo usuário, em coordenadas da página do PDF (pontos)."""

    page: int  # 0-based
    rect: tuple[float, float, float, float]


@dataclass
class ReviewDecision:
    approved: bool
    extra_names: list[str] = field(default_factory=list)
    manual_areas: list[ManualArea] = field(default_factory=list)

    @classmethod
    def approve(cls, extra_names=(), manual_areas=()) -> "ReviewDecision":
        return cls(True, list(extra_names), list(manual_areas))

    @classmethod
    def cancel(cls) -> "ReviewDecision":
        return cls(False)

    @property
    def changes_redaction(self) -> bool:
        return bool(self.extra_names or self.manual_areas)


@dataclass
class ReviewRequest:
    """O que o usuário vê antes de aprovar. Fica só no computador."""

    source: Path
    redacted_pdf: Path | None  # None no DOCX: a revisão mostra o texto (text_preview)
    summary: dict
    candidates: list[NameCandidate]
    image_pages: list[int]  # 1-based: páginas com imagem (assinatura, carimbo, foto)
    ocr_pages: list[int] = field(default_factory=list)  # 1-based: lidas por OCR
    text_preview: str = ""


ReviewCallback = Callable[[ReviewRequest], ReviewDecision]


def _clean_candidate(text: str, before: str) -> str | None:
    words = text.split()
    while words and (words[0].upper() in SENTENCE_STARTERS or words[0].upper() in LEGAL_CAPS_TERMS
                     or words[0].lower() in _CONNECTORS):
        words.pop(0)
    while words and words[-1].lower() in _CONNECTORS:
        words.pop()
    core = [w for w in words if w.lower() not in _CONNECTORS]
    if len(core) < 2:
        return None
    upper = {w.upper() for w in core}
    if upper & LEGAL_CAPS_TERMS or upper & REVIEW_IGNORED_WORDS:
        return None
    previous = before.split()[-1].upper() if before.split() else ""
    if previous in NOT_PERSON_CONTEXT:
        return None
    return " ".join(words)


def find_name_candidates(page_texts: list[str]) -> list[NameCandidate]:
    """Sequências de 2+ palavras com maiúscula que podem ser nome de pessoa.

    Recebe o texto de cada página do PDF já tarjado: o que as regras pegaram
    já virou placeholder e não aparece aqui.
    """
    found: dict[str, tuple[str, list[int]]] = {}
    for number, raw in enumerate(page_texts, 1):
        text = " ".join(raw.split())
        for match in CANDIDATE_PATTERN.finditer(text):
            candidate = _clean_candidate(match.group(1), text[max(0, match.start() - 40):match.start()])
            if not candidate:
                continue
            key = candidate.upper()
            shown, pages = found.setdefault(key, (candidate, []))
            if number not in pages:
                pages.append(number)
    return [NameCandidate(shown, tuple(pages)) for shown, pages in found.values()]


def build_review_request(source: Path, redaction: "RedactionResult") -> ReviewRequest:
    with fitz.open(redaction.pdf_path) as doc:
        page_texts = [page.get_text() for page in doc]
    return ReviewRequest(
        source=source,
        redacted_pdf=redaction.pdf_path,
        summary=redaction.summary(),
        candidates=find_name_candidates(page_texts),
        image_pages=list(redaction.image_pages),
        ocr_pages=list(redaction.ocr_pages),
    )


def build_docx_review_request(source: Path, redaction) -> ReviewRequest:
    """Revisão do DOCX tarjado: sem páginas, mostra o texto como vai ao MinerU."""
    from src.document_pipeline.redact_docx import docx_text

    text = docx_text(redaction.path)
    return ReviewRequest(
        source=source,
        redacted_pdf=None,
        summary=redaction.summary(),
        candidates=[NameCandidate(c.text, ()) for c in find_name_candidates([text])],
        image_pages=[],
        text_preview=text,
    )
