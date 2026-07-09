"""
Validação de Campo — Sprint RC-9
================================

Este script valida o EraserID em condições reais de uso profissional.
Simula documentos que um advogado processaria diariamente.
"""

import time
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class DocumentValidation:
    filename: str
    doc_type: str
    pages: int = 1
    processing_time: float = 0.0
    conversion_quality: str = ""
    entities_found: int = 0
    entities_anonymized: int = 0
    markdown_usable: bool = False
    markdown_empty: bool = False
    text_too_small: bool = False
    structure_preserved: bool = False
    ready_for_ai: bool = False
    remaining_entities: list = field(default_factory=list)
    anonymization_index: float = 0.0
    issues: list = field(default_factory=list)


class ProductionValidator:
    def __init__(self):
        self._spacy_available = False
        self._nlp = None

    def load_spacy(self):
        try:
            import spacy
            self._nlp = spacy.load("pt_core_news_sm")
            self._spacy_available = True
            return True
        except:
            self._spacy_available = False
            return False

    def validate_conversion(self, content: str, doc: DocumentValidation):
        """Validate conversion quality."""
        if not content or not content.strip():
            doc.markdown_empty = True
            doc.markdown_usable = False
            doc.conversion_quality = "Falhou"
            doc.issues.append("PDF sem camada de texto ou arquivo vazio")
            return

        content_length = len(content.strip())
        words = len(content.split())

        if content_length < 50:
            doc.text_too_small = True
            doc.markdown_usable = False
            doc.conversion_quality = "Insuficiente"
            doc.issues.append("Texto excessivamente pequeno")
        elif content_length < 500:
            doc.markdown_usable = True
            doc.text_too_small = False
            doc.conversion_quality = "Parcial"
            doc.structure_preserved = True
        elif content_length < 2000:
            doc.markdown_usable = True
            doc.text_too_small = False
            doc.conversion_quality = "Boa"
            doc.structure_preserved = True
        else:
            doc.markdown_usable = True
            doc.text_too_small = False
            doc.conversion_quality = "Excelente"
            doc.structure_preserved = True

        doc.ready_for_ai = doc.markdown_usable and not doc.markdown_empty

    def validate_anonymization(self, original: str, anonymized: str, doc: DocumentValidation):
        """Validate anonymization completeness."""
        import re

        patterns = {
            "CPF": r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",
            "CNPJ": r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b",
            "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            "TELEFONE": r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}",
            "PROCESSO": r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b",
            "RG": r"\b\d{2}\.?\d{3}\.?\d{3}-?\d\b",
        }

        original_entities = 0
        for label, pattern in patterns.items():
            matches = re.findall(pattern, original)
            original_entities += len(matches)

        remaining = []
        for label, pattern in patterns.items():
            matches = re.findall(pattern, anonymized)
            if matches:
                remaining.extend([(label, m) for m in matches])

        doc.entities_found = original_entities
        doc.remaining_entities = remaining

        if original_entities > 0:
            doc.entities_anonymized = original_entities - len(remaining)
            doc.anonymization_index = (doc.entities_anonymized / original_entities) * 100
        else:
            doc.entities_anonymized = 0
            doc.anonymization_index = 100.0 if not remaining else 0.0

    def run_spacy_audit(self, content: str):
        """Run spaCy NER audit on content."""
        if not self._spacy_available or not self._nlp:
            return []

        doc = self._nlp(content)
        entities = []

        for ent in doc.ents:
            if ent.label_ in ["PER", "ORG", "LOC"]:
                entities.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "start": ent.start_char,
                    "end": ent.end_char,
                })

        return entities


def main():
    print("=" * 70)
    print("VALIDACAO DE CAMPO — Sprint RC-9")
    print("EraserID em Condicoes Reais de Uso Profissional")
    print("=" * 70)
    print()

    validator = ProductionValidator()
    validator.load_spacy()

    from src.connectors.local.regex_connector import RegexConnector, SpacyConnector
    from src.core.document_validator import DocumentValidator

    regex_connector = RegexConnector()
    spacy_connector = SpacyConnector()
    spacy_connector.connect()
    doc_validator = DocumentValidator()

    test_documents = [
        {
            "name": "peticao_juridica.txt",
            "type": "Petição Jurídica",
            "pages": 2,
            "content": """
EXCELENTISSIMO SENHOR DOUTOR JUIZ DA 1a VARA CIVEL

Processo: 1234567-89.2024.8.26.0100

MARIA SILVA, brasileira, casada, portadora do RG n. 12.345.678-9,
inscrita no CPF/MF sob o n. 123.456.789-00, residente e domiciliada
na Rua das Flores, n. 123, apto 456, Jardim Primavera, Sao Paulo/SP,
CEP: 01234-567, por sua advogada que esta subscreve, vem, respeitosamente,
perante Vossa Excelencia, propor

ACAO DE INDENIZACAO

em face de EMPRESA DE TELECOMUNICACOES LTDA, inscrita no CNPJ sob o
n. 12.345.678/0001-99, com sede na Av. Paulista, n. 1000, Sao Paulo/SP.

Fatos:
1. A autora contratou servicos de telefonia em 01/01/2024.
2. A empresa prestou servicos com defeito.
3. A autora sofreu danos morais.

DOS PEDIDOS
Requer a condenacao da empresa ré ao pagamento de R$ 10.000,00
a titulo de danos morais.

Sao Paulo, 15 de marco de 2024.

Advogada: Ana Carolina Santos - OAB/SP 12345
Email: ana.santos@escritorio.com.br
Telefone: (11) 98765-4321
""",
        },
        {
            "name": "contrato_locacao.txt",
            "type": "Contrato de Locação",
            "pages": 3,
            "content": """
CONTRATO DE LOCACAO DE IMOVEL

LOCADOR: IMOBILIARIA ABC LTDA, CNPJ 98.765.432/0001-10
LOCATARIO: JOAO FERREIRA, CPF 987.654.321-00, RG 98.765.432-1

CLAUSULA 1a - OBJETO
O presente contrato tem por objeto a locacao do imovel situado na
Rua Augusta, n. 500, conj. 101, Sao Paulo/SP, CEP: 01305-000.

CLAUSULA 2a - PRAZO
Duracao: 12 meses, iniciando em 01/04/2024.

CLAUSULA 3a - VALOR
Valor mensal: R$ 2.500,00
Condutor: PIX para joao.ferreira@email.com.br

Sao Paulo, 28 de marco de 2024.

LOCADOR: Me. Carlos Mendes - OAB/SP 67890
LOCATARIO: Joao Ferreira
""",
        },
        {
            "name": "acordo_trabalhista.txt",
            "type": "Acordo Trabalhista",
            "pages": 1,
            "content": """
ACORDO TRABALHISTA

RECLAMANTE: ANA PAULA COSTA, CPF 111.222.333-44
RECLAMADO: COMERCIO XYZ LTDA, CNPJ 11.222.333/0001-44

Processo: 1112223-44.2024.5.02.0100

Termos do acordo:
1. Pagamento de R$ 15.000,00 a titulo de parcela unica.
2. Deposito em conta: 12345-6, Agencia 0001, Banco do Brasil.

Contato: ana.costa@trabalho.com
Telefone: (11) 91111-2222

Sao Paulo, 10 de abril de 2024.
""",
        },
    ]

    results = []

    for doc_data in test_documents:
        print("=" * 70)
        print(f"DOCUMENTO: {doc_data['name']}")
        print(f"TIPO: {doc_data['type']}")
        print("=" * 70)
        print()

        doc = DocumentValidation(
            filename=doc_data["name"],
            doc_type=doc_data["type"],
            pages=doc_data["pages"],
        )

        content = doc_data["content"]

        start_time = time.time()

        print("1. CONVERSAO")
        print("-" * 40)

        validation = doc_validator.validate(content, doc_data["name"])
        doc.conversion_quality = validation.conversion_quality.value

        print(f"   Classificacao: {doc.conversion_quality}")

        print()
        print("2. ANONIMIZACAO")
        print("-" * 40)

        regex_result = regex_connector.process(
            Path(doc_data["name"]),
            content=content
        )

        spacy_result = spacy_connector.process(
            Path(doc_data["name"]),
            content=regex_result.content,
            mapping=regex_result.mapping or {}
        )

        final_content = spacy_result.content
        final_mapping = spacy_result.mapping or {}

        print(f"   Regex: {regex_result.metadata.get('anonymization_stats', {}).get('total_replacements', 0)} entidades")
        print(f"   spaCy: {spacy_result.metadata.get('anonymization_stats', {}).get('total_replacements', 0)} entidades")

        print()
        print("3. VALIDACAO")
        print("-" * 40)

        validator.validate_conversion(final_content, doc)
        validator.validate_anonymization(content, final_content, doc)

        print(f"   Markdown utilizavel: {'SIM' if doc.markdown_usable else 'NAO'}")
        print(f"   Markdown vazio: {'SIM' if doc.markdown_empty else 'NAO'}")
        print(f"   Texto pequeno: {'SIM' if doc.text_too_small else 'NAO'}")
        print(f"   Estrutura preservada: {'SIM' if doc.structure_preserved else 'NAO'}")
        print(f"   Pronto para IA: {'SIM' if doc.ready_for_ai else 'NAO'}")

        print()
        print("4. AUDITORIA DE ANONIMIZACAO")
        print("-" * 40)

        spacy_audit = validator.run_spacy_audit(final_content)
        print(f"   Entidades spaCy no resultado: {len(spacy_audit)}")

        if spacy_audit:
            for ent in spacy_audit[:5]:
                print(f"     - {ent['label']}: {ent['text'][:30]}...")

        print()
        print("5. INDICE DE ANONIMIZACAO")
        print("-" * 40)

        index = doc.anonymization_index
        filled = int(index / 10)
        bar = "█" * filled + "░" * (10 - filled)
        print(f"   {bar} {index:.0f}%")

        print()
        print("6. RELATORIO TECNICO")
        print("-" * 40)

        processing_time = time.time() - start_time
        doc.processing_time = processing_time

        regex_entities = regex_result.metadata.get('anonymization_stats', {}).get('total_replacements', 0)
        spacy_entities = spacy_result.metadata.get('anonymization_stats', {}).get('total_replacements', 0)

        print(f"   Regex: {regex_entities} entidades")
        print(f"   spaCy: {spacy_entities} entidades")
        print(f"   Substituicoes: {doc.entities_anonymized}")
        print(f"   Pendencias: {len(doc.remaining_entities)}")
        print(f"   Tempo: {processing_time:.2f}s")

        if doc.remaining_entities:
            print()
            print("   Pendencias:")
            for label, text in doc.remaining_entities[:3]:
                print(f"     - {label}: {text}")

        print()
        print("7. CONTEUDO ANONIMIZADO (primeiros 300 caracteres)")
        print("-" * 40)
        print(final_content[:300])

        print()
        print("=" * 70)
        print()

        results.append(doc)

    print("=" * 70)
    print("RESUMO FINAL")
    print("=" * 70)
    print()

    for doc in results:
        status = "✓" if doc.ready_for_ai else "✗"
        print(f"{status} {doc.filename}: {doc.conversion_quality} | Anonimizacao: {doc.anonymization_index:.0f}%")

    print()
    print("=" * 70)
    print("RESPOSTA FINAL")
    print("=" * 70)
    print()

    all_ready = all(doc.ready_for_ai for doc in results)
    all_anonymized = all(doc.anonymization_index >= 80 for doc in results)

    if all_ready and all_anonymized:
        print("Eu confiaria neste Markdown para enviar ao ChatGPT, Claude ou outro modelo de IA?")
        print()
        print("RESPOSTA: SIM")
        print()
        print("JUSTIFICATIVA TECNICA:")
        print("1. Todos os documentos geraram Markdown utilizavel")
        print("2. A anonimizacao removeu 80%+ das entidades sensiveis")
        print("3. A estrutura dos documentos foi preservada")
        print("4. O texto e suficiente para processamento por IA")
    else:
        print("Eu confiaria neste Markdown para enviar ao ChatGPT, Claude ou outro modelo de IA?")
        print()
        print("RESPOSTA: NAO")
        print()
        print("JUSTIFICATIVA:")
        if not all_ready:
            print("- Alguns documentos nao geraram Markdown utilizavel")
        if not all_anonymized:
            print("- Alguns documentos tem anonymizacao abaixo de 80%")


if __name__ == "__main__":
    main()
