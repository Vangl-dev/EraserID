# Validation Engine — Auditor de Segurança para IA

**EraserID — Épico 8, Sprint 8.0.0**

---

## Objetivo

O Validation Engine analisa o documento anonimizado e gera um
parecer técnico indicando se o documento está apto para ser
enviado a uma IA.

** IMPORTANTE:** O Validation Engine é um auxílio e **não substitui
a revisão humana**, especialmente em documentos jurídicos.

---

## Níveis de Validação

| Nível | Score | Significado |
|-------|-------|-------------|
| **VERDE** | 90-100 | Documento aparentemente seguro |
| **AMARELO** | 70-89 | Pequenas entidades remanescentes |
| **LARANJA** | 50-69 | Diversas entidades sensíveis encontradas |
| **VERMELHO** | 0-49 | Documento NÃO recomendado para envio |

---

## Verificações

### Dados Estruturados

| Tipo | Severidade | Peso |
|------|------------|------|
| CPF | Alta | 20 |
| CNPJ | Alta | 20 |
| Processo CNJ | Alta | 20 |
| RG | Alta | 15 |
| OAB | Média | 10 |
| Telefone | Média | 10 |
| Email | Média | 10 |
| URL | Baixa | 5 |
| IP | Baixa | 5 |

### Entidades Nomeadas (NER)

| Tipo | Severidade | Peso |
|------|------------|------|
| Pessoas | Média | 25 |
| Empresas | Média | 20 |
| Locais | Baixa | 10 |

---

## Cálculo do Score

```
Score = 100 - Σ(peso × quantidade)
```

**Exemplo:**
- 1 CPF encontrado: 100 - 20 = 80
- 1 CPF + 1 CNPJ: 100 - 20 - 20 = 60
- 1 CPF + 1 CNPJ + 1 Processo: 100 - 20 - 20 - 20 = 40

---

## Saída

Após cada processamento, o EraserID gera automaticamente:

```
output/
├── documento.md
├── documento_anon.md
├── documento.yaml
├── documento_quality.json
└── documento_validation.json
```

### Formato do validation.json

```json
{
  "document_name": "procuracao",
  "level": "amarelo",
  "score": 75,
  "total_residual_entities": 3,
  "residual_entities": [
    {"type": "pessoa", "value": "[PESSOA_001]", "severity": "medium"},
    {"type": "pessoa", "value": "[PESSOA_002]", "severity": "medium"},
    {"type": "local", "value": "[LOCAL_001]", "severity": "low"}
  ],
  "recommendations": [
    "Permanecem 2 nome(s) próprio(s).",
    "Permanecem 1 localidade(s).",
    "Revisão manual recomendada antes do envio a IA."
  ],
  "checks_passed": ["residual_cpf", "residual_cnpj", ...],
  "checks_failed": ["residual_pessoa", "residual_local"],
  "is_safe": false
}
```

---

## Recomendações

O Validation Engine gera mensagens claras:

- **VERDE:** "Todos os identificadores foram removidos."
- **AMARELO:** "Permanecem X entidade(s)."
- **LARANJA:** "Revisão manual recomendada antes do envio a IA."
- **VERMELHO:** "Documento NÃO recomendado para envio a IA."

**Nunca afirma que o documento está "100% seguro".**

---

## Limitações

1. **Sem análise semântica:** Não verifica se o conteúdo faz
   sentido após a anonimização.

2. **Depende do NER:** Entidades não detectadas pelo spaCy
   não são contabilizadas.

3. **Sem contexto jurídico:** Não distingue entre dados
   sensíveis e dados públicos.

4. **Peso fixo:** Os pesos são fixos e podem não refletir
   a importância real em todos os contextos.

5. **Não substitui revisão humana:** É apenas um auxílio
   automatizado.

---

## Uso Programático

```python
from src.validation import ValidationEngine

engine = ValidationEngine()

result = engine.validate(
    anonymized_content=texto_anonimizado,
    metadata=result.metadata,
    document_name="procuracao",
)

# Verificar nível
if result.level == ValidationLevel.VERDE:
    print("Documento aparentemente seguro")
else:
    print(f"Documento requer revisão: {result.level.value}")

# Acessar recomendações
for rec in result.recommendations:
    print(f"- {rec}")

# Salvar relatório
engine.save_report(result, Path("output/validation.json"))
```

---

## Arquitetura

```
src/validation/
├── __init__.py
└── validation_engine.py
    ├── ValidationLevel (Enum)
    ├── ResidualEntity
    ├── ValidationResult
    ├── ValidationCheck
    └── ValidationEngine
```

---

## Fluxo Completo

```
Documento (PDF)
    ↓
[Engine] → Markdown
    ↓
[Regex] → Anonimização de dados estruturados
    ↓
[spaCy] → Anonimização de entidades nomeadas
    ↓
[LegalContextRecognizer] → Complemento jurídico
    ↓
[Exportadores] → Arquivos de saída
    ↓
[QualityEvaluator] → Métricas de qualidade
    ↓
[ValidationEngine] → Parecer de segurança
```

---

*Validation Engine — Épico 8, Sprint 8.0.0*
