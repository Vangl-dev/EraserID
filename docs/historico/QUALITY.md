# Sistema de Avaliação da Qualidade

**EraserID — Épico 7, Sprint 7.0.0**

---

## Visão Geral

O Sistema de Avaliação da Qualidade mede objetivamente a qualidade
dos documentos processados pelo EraserID.

---

## Métricas Implementadas

### Conversão

| Métrica | Descrição |
|---------|-----------|
| `characters` | Total de caracteres extraídos |
| `words` | Total de palavras |
| `lines` | Total de linhas |
| `pages` | Páginas processadas |
| `processing_time` | Tempo de processamento (segundos) |

### Anonimização

| Métrica | Descrição |
|---------|-----------|
| `cpf.found` | CPFs encontrados no texto original |
| `cpf.anonymized` | CPFs anonimizados |
| `cpf.coverage` | Percentual de cobertura |
| `cnpj.found` | CNPJs encontrados |
| `cnpj.anonymized` | CNPJs anonimizados |
| `processo.found` | Processos CNJ encontrados |
| `processo.anonymized` | Processos anonimizados |
| `telefone.found` | Telefones encontrados |
| `telefone.anonymized` | Telefones anonimizados |
| `email.found` | Emails encontrados |
| `email.anonymized` | Emails anonimizados |

### NER (Named Entity Recognition)

| Métrica | Descrição |
|---------|-----------|
| `persons_detected` | Pessoas detectadas (spaCy + LegalContext) |
| `organizations_detected` | Empresas detectadas |
| `locations_detected` | Locais detectados |

---

## Cobertura

### Cobertura Regex

Calculada automaticamente baseada na quantidade de entidades
encontradas vs. anonimizadas por regex.

```
Cobertura Regex = (Total Anonimizados / Total Encontrados) × 100
```

**Exemplo:**
- 10 CPFs encontrados, 8 anonimizados
- 5 CNPJs encontrados, 5 anonimizados
- **Cobertura Regex = (8 + 5) / (10 + 5) × 100 = 86.67%**

### Cobertura NER

Indica se entidades nomeadas foram detectadas.

```
Cobertura NER = 100% (se total > 0) ou 0%
```

### Score Geral

Composto pelas coberturas de conversão, anonimização e NER.

```
Score = Média das coberturas válidas
```

---

## Saída

Após cada processamento, o EraserID gera automaticamente:

```
output/
├── documento.md              # Markdown original
├── documento_anon.md         # Markdown anonimizado
├── documento.yaml            # Mapping de anonimização
└── documento_quality.json    # Relatório de qualidade
```

### Formato do quality.json

```json
{
  "document_name": "procuracao",
  "conversion": {
    "characters": 2450,
    "words": 380,
    "lines": 45,
    "pages": 1,
    "processing_time": 0.125
  },
  "anonymization": {
    "cpf": {"found": 3, "anonymized": 3, "coverage": 100.0},
    "cnpj": {"found": 1, "anonymized": 1, "coverage": 100.0},
    "processo": {"found": 2, "anonymized": 2, "coverage": 100.0},
    "telefone": {"found": 4, "anonymized": 4, "coverage": 100.0},
    "email": {"found": 2, "anonymized": 2, "coverage": 100.0}
  },
  "ner": {
    "persons_detected": 5,
    "organizations_detected": 2,
    "locations_detected": 1,
    "total": 8
  },
  "coverage": {
    "regex": 100.0,
    "ner": 100.0,
    "overall": 100.0
  }
}
```

---

## Interpretação

### Score Alto (80-100%)

- Conversão completa
- Anonimização eficaz
- Entidades bem detectadas

### Score Médio (50-79%)

- Conversão parcial
- Algumas entidades não anonimadas
- NER pode estar falhando

### Score Baixo (<50%)

- Problemas na conversão
- Muitas entidades expostas
- NER com baixo recall

---

## Limitações

1. **Cobertura NER binária:** Retorna 100% se qualquer entidade
   for detectada, 0% caso contrário.

2. **Sem ground truth:** Não compara com dados anotados manualmente.

3. **Apenas regex:** A cobertura de anonimização mede apenas
   dados estruturados (CPF, CNPJ, etc.), não nomes.

4. **Sem análise semântica:** Não verifica se o conteúdo faz
   sentido após a anonimização.

---

## Uso Programático

```python
from src.quality import QualityEvaluator

evaluator = QualityEvaluator()

metrics = evaluator.evaluate(
    original_content=texto_original,
    anonymized_content=texto_anonimizado,
    metadata=result.metadata,
    document_name="procuracao",
)

# Acessar métricas
print(f"Caracteres: {metrics.conversion.characters}")
print(f"Cobertura Regex: {metrics.regex_coverage}%")
print(f"Score Geral: {metrics.overall_score}")

# Salvar relatório
evaluator.save_report(metrics, Path("output/quality.json"))
```

---

## Arquitetura

```
src/quality/
├── __init__.py
└── quality_evaluator.py
    ├── ConversionMetrics
    ├── AnonymizationMetrics
    ├── NERMetrics
    ├── QualityMetrics
    └── QualityEvaluator
```

---

*Sistema de Avaliação da Qualidade — Épico 7, Sprint 7.0.0*
