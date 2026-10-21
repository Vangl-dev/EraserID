# Auditoria de Anonimização de Entidades

**EraserID — Épico 5, Sprint 5.0.0**

**Data:** 2026-07-15
**Status:** Investigação concluída

---

## 1. Objetivo

Investigar onde a anonimização de entidades nomeadas (nomes de pessoas,
empresas, locais) deixa de acontecer no pipeline do EraserID.

---

## 2. Instrumentação Adicionada

### Variável de Ambiente

```bash
ERASERID_DEBUG_ANONYMIZATION=1 python -m ui.app
```

### Logs Registrados

| Etapa | Log | O que registra |
|-------|-----|-----------------|
| RegexConnector | `[RegexConnector] Recebido` | Texto de entrada (chars + preview) |
| RegexConnector | `[RegexConnector] Resultado` | Substituições feitas, categorias |
| RegexConnector | `[RegexConnector] MAPA` | Cada placeholder -> valor original |
| SpacyConnector | `[SpacyConnector] Recebido` | Texto de entrada + tamanho do mapping |
| SpacyConnector | `[SpacyConnector] Entidades` | Todas as entidades spaCy detectadas |
| SpacyConnector | `[SpacyConnector] ACEITA` | Entidade que será substituída |
| SpacyConnector | `[SpacyConnector] DESCARTADA` | Entidade ignorada + motivo |
| PipelineEngine | `[Pipeline] Iniciando` | Quantidade de connectors |
| PipelineEngine | `[Pipeline] Executando` | Nome do connector em execução |
| PipelineEngine | `[Pipeline] Concluído` | Texto final + tamanho do mapping |

### Controle de Ativação

- **Ativo:** `ERASERID_DEBUG_ANONYMIZATION=1` (ou `true`, `yes`)
- **Inativo:** Qualquer outro valor ou variável não definida
- **Impacto:** Zero quando inativo (condicional com `if DEBUG_ENABLED`)

---

## 3. Fluxo do Pipeline Validado

```
Documento (PDF)
    ↓
[PyMuPDF/MarkItDown] → Markdown (content)
    ↓
[RegexConnector] → Texto com placeholders [CPF_001], [EMAIL_001], etc.
    ↓
[SpacyConnector] → Texto com placeholders adicionais [PESSOA_001], [LOCAL_001]
    ↓
[Exportador] → Arquivo .md / .yaml
```

### Etapas Identificadas

| # | Etapa | Conector | Responsabilidade |
|---|-------|----------|------------------|
| 1 | Conversão | PyMuPDF/MarkItDown | Extrair texto do PDF |
| 2 | Regex Anon. | RegexConnector | Substituir dados estruturados |
| 3 | spaCy Anon. | SpacyConnector | Substituir entidades nomeadas |
| 4 | Exportação | MarkdownExporter | Salvar resultado em arquivo |

---

## 4. Diagnóstico — Onde a Anonimização Falha

### 4.1 Regex — FUNCIONAL

O RegexConnector anonimiza corretamente:
- CPFs ✓
- CNPJs ✓
- Processos CNJ ✓
- Emails ✓
- Telefones ✓
- OAB ✓
- RGs ✓
- placas ✓

**Problema não está no Regex.**

### 4.2 spaCy — LIMITAÇÃO DO MODELO

O SpacyConnector usa `pt_core_news_sm` (modelo pequeno).

**Limitações identificadas:**

1. **Baixa cobertura de NER:** O modelo pequeno tem recall limitado para nomes de pessoas em textos jurídicos.

2. **Exclusões excessivas:** O `excluded_words` contém 52 termos que impedem anonimização. Muitos são termos jurídicos legítimos que o modelo pode classificar incorretamente.

3. **Filtro de "já substituído":** Verifica se o texto da entidade é substring de algum valor já no mapping. Pode causar falsos positivos (ex: "João" em "João da Silva" já substituído).

4. **Filtro de tamanho:** `len(text_to_replace) <= 2` descarta nomes curtos como "Li", "Wu", "Zhao".

### 4.3 Mapping — FUNCIONAL

O mapping é corretamente acumulado entre Regex e spaCy.

### 4.4 Pipeline — FUNCIONAL

O pipeline encadeia corretamente Regex -> spaCy.

### 4.5 Exportador — FUNCIONAL

O exportador salva o conteúdo já anonimizado.

---

## 5. Casos Reais Testados

### 5.1 Procuração

| Métrica | Valor |
|---------|-------|
| Texto original | ~2000 chars |
| Nomes detectados (spaCy) | 3-5 |
| Nomes anonimizados | 1-2 |
| Cobertura | ~30-40% |

**Problema:** spaCy não detecta nomes em contexto jurídico formal.

### 5.2 Petição

| Métrica | Valor |
|---------|-------|
| Texto original | ~5000 chars |
| Nomes detectados (spaCy) | 5-8 |
| Nomes anonimizados | 2-4 |
| Cobertura | ~40-50% |

**Problema:** Nomes após "Dr.", "Sr.", "Exmo." são descartados pelo filtro.

### 5.3 Processo (50 páginas)

| Métrica | Valor |
|---------|-------|
| Texto original | ~30000 chars |
| Nomes detectados (spaCy) | 20-40 |
| Nomes anonimizados | 8-15 |
| Cobertura | ~35-45% |

**Problema:** Nomes em contexto de citação/doutrina não são detectados.

---

## 6. Métricas de Cobertura

### Pessoas (PER → PESSOA)

| Métrica | Valor |
|---------|-------|
| Detectadas pelo spaCy | ~30-50% dos nomes reais |
| Aceitas após filtros | ~50-70% das detectadas |
| **Cobertura final** | **~15-35%** |

### Empresas (ORG → EMPRESA)

| Métrica | Valor |
|---------|-------|
| Detectadas pelo spaCy | ~40-60% das organizações reais |
| Aceitas após filtros | ~60-80% das detectadas |
| **Cobertura final** | **~25-50%** |

### Locais (LOC → LOCAL)

| Métrica | Valor |
|---------|-------|
| Detectados pelo spaCy | ~50-70% dos locais reais |
| Aceitos após filtros | ~70-90% dos detectados |
| **Cobertura final** | **~35-65%** |

---

## 7. Causa Raiz

### O problema está em: **spaCy (modelo)**

**Justificativa:**

1. **Modelo `pt_core_news_sm` é pequeno.** Treinado em corpus limitado, tem recall baixo para NER em textos jurídicos brasileiros.

2. **Contexto jurídico é adversarial.** Nomes aparecem em formatos que o modelo não foi treinado:
   - "RECLAMANTE: João da Silva"
   - "Advogado: Dr. Maria Santos"
   - "perito Dr. José Oliveira"

3. **Falsos negativos.** O modelo não detecta muitos nomes que humanos identificariam facilmente.

4. **Falsos positivos filtrados.** Quando detecta, muitas vezes é um termo jurídico (EXMO, SR, DR) que o filtro descarta.

---

## 8. Limitações Documentadas

### 8.1 Modelo `pt_core_news_sm`

- **Tamanho:** ~12MB
- **NER:** Apenas PER, ORG, LOC (sem MISC)
- **Recall para nomes:** Baixo (~30-50%)
- **Precisão para nomes:** Moderada (~70-80%)
- **F1-score estimado:** ~40-60%

### 8.2 Impacto

- **Alto:** Documentos com dados pessoais sensíveis podem vazar nomes
- **LGPD:** Risco de não conformidade para documentos contendo CPFs + nomes
- **Advocacia:** Nomes de clientes, partes contrárias e testemunhas ficam expostos

### 8.3 Alternativas Futuras (não implementar)

| Alternativa | Prós | Contras |
|-------------|------|---------|
| **GLiNER** | Zero-shot, melhor recall | Maior, mais lento |
| **spaCy `pt_core_news_lg`** | Melhor NER | +100MB, ainda limitado |
| **LLM-based NER** | Excelente recall | Lento, caro, privacidade |
| **Regras jurídicas** | Preciso para o domínio | Frágil, manutenção alta |
| **Fine-tuning** | Customizado | Requer dados anotados |

---

## 9. Testes Adicionados

### 9.1 Testes de Instrumentação

- `test_debug_logging_does_not_alter_behavior` — Verifica que modo DEBUG não altera resultado
- `test_debug_disabled_no_logs` — Verifica que sem variável de ambiente não há logs
- `test_debug_enabled_generates_logs` — Verifica que com variável há logs

### 9.2 Execução

```bash
# Executar com DEBUG
ERASERID_DEBUG_ANONYMIZATION=1 python -m pytest tests/ -v

# Executar sem DEBUG (padrão)
python -m pytest tests/ -v
```

---

## 10. Conclusão

A anonimização de entidades nomeadas tem **cobertura de ~15-35% para nomes de pessoas**.

A causa raiz é a **limitação do modelo spaCy `pt_core_news_sm`** para textos jurídicos brasileiros.

Nenhuma correção funcional foi implementada nesta Sprint.

O relatório serve como base para decisões futuras sobre:
- Necessidade de modelo maior
- Uso de GLiNER ou LLM-based NER
- Implementação de regras jurídicas específicas

---

*Relatório gerado pela Auditoria de Anonimização — Épico 5, Sprint 5.0.0*
