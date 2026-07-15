# Relatório do Laboratório de Casos Reais

**EraserID — Epic 4, Sprint 4.0.0**

**Data:** 2026-07-15
**Status:** Em andamento

---

## 1. Objetivo

Este relatório documenta a infraestrutura do Laboratório de Casos Reais do EraserID, criado para avaliar e melhorar a qualidade da conversão de PDFs jurídicos para Markdown.

O foco é construir um **catálogo de problemas reais** que servirá de base para todas as futuras decisões técnicas.

---

## 2. Escopo

### 2.1 Documentos

| Categoria | Qtd | Descrição |
|-----------|-----|-----------|
| jucesp | 1 | Fichas cadastrais da Junta Comercial |
| tribunais | 1 | Acórdãos e sentenças |
| contratos | 1 | Contratos e instrumentos jurídicos |
| peticoes | 1 | Petições iniciais e contestações |
| matriculas | 1 | Matrículas de imóveis |
| digitalizados | 1 | Placeholder para PDFs escaneados |
| inventarios | 2 | Placeholders para inventários |
| **Total** | **8** | |

> **Nota:** 5 documentos são PDFs de teste unitário existentes. 3 são placeholders para documentos reais que serão adicionados.

### 2.2 Engines

| Engine | Status | Capacidades |
|--------|--------|-------------|
| PyMuPDF | ✅ Ativo | PDF → Markdown |
| MarkItDown | ✅ Ativo | DOCX, ODT, TXT, HTML → Markdown |
| MinerU | ⚠️ Stub | PDF (NotImplementedError) |
| OCR | ⚠️ Stub | PDF, PNG, JPG (NotImplementedError) |

---

## 3. Estrutura do Laboratório

```
tests/laboratory/
├── __init__.py                    # Pacote Python
├── catalog.yaml                   # Catálogo de documentos
├── run_benchmark.py               # Runner de benchmark
├── DOCUMENT_REPORT_TEMPLATE.md    # Template por documento
├── PROBLEM_CLASSIFICATION.md      # Classificação de problemas
├── jucesp/                        # PDFs JUCESP
├── tribunais/                     # PDFs de tribunais
├── contratos/                     # PDFs de contratos
├── inventarios/                   # PDFs de inventários
├── matriculas/                    # PDFs de matrículas
└── digitalizados/                 # PDFs escaneados
```

---

## 4. Metodologia

### 4.1 Execução do Benchmark

```bash
# Executar benchmark completo
python -m tests.laboratory.run_benchmark

# Ou importar e usar programaticamente
from tests.laboratory import load_catalog, run_benchmark
```

### 4.2 Métricas Coletadas

Para cada combinação (documento × engine):

| Métrica | Descrição |
|---------|-----------|
| `processing_time` | Tempo de conversão em segundos |
| `characters` | Total de caracteres extraídos |
| `words` | Total de palavras |
| `lines` | Total de linhas |
| `tables_detected` | Tabelas detectadas no Markdown |
| `titles_found` | Títulos encontrados (h1-h6) |
| `processos_found` | Números de processo CNJ |
| `cpfs_found` | CPFs detectados |
| `cnpjs_found` | CNPJs detectados |

### 4.3 Classificação de Problemas

Cada problema é classificado em uma das categorias:

| Categoria | Exemplo |
|-----------|---------|
| **Extração** | Texto faltando, caracteres corrompidos |
| **Layout** | Colunas misturadas, hierarquia errada |
| **OCR** | Baixa qualidade, rotação incorreta |
| **Anonimização** | Dados sensíveis não detectados |
| **Exportação** | Markdown mal formatado |
| **Benchmark** | Engine não disponível |

---

## 5. Catálogo de Documentos

### DOC-001: jucesp_simples.pdf

| Campo | Valor |
|-------|-------|
| Categoria | jucesp |
| Origem | JUCESP — Ficha Cadastral Simplificada |
| Tipo | Ficha Cadastral |
| Páginas | 1 |
| Tabelas | Sim |
| Multi-coluna | Não |
| PDF Digital | Sim |
| PDF Escaneado | Não |

### DOC-002: acordao_simples.pdf

| Campo | Valor |
|-------|-------|
| Categoria | tribunais |
| Origem | Tribunal — Acórdão Simplificado |
| Tipo | Acórdão |
| Páginas | 2 |
| Tabelas | Não |
| Multi-coluna | Não |
| PDF Digital | Sim |
| PDF Escaneado | Não |

### DOC-003: contrato_consultoria.pdf

| Campo | Valor |
|-------|-------|
| Categoria | contratos |
| Origem | Contrato de Consultoria — Modelo |
| Tipo | Contrato |
| Páginas | 4 |
| Tabelas | Sim |
| Multi-coluna | Não |
| PDF Digital | Sim |
| PDF Escaneado | Não |

### DOC-004: peticao_simples.pdf

| Campo | Valor |
|-------|-------|
| Categoria | peticoes |
| Origem | Petição Inicial — Modelo |
| Tipo | Petição |
| Páginas | 3 |
| Tabelas | Não |
| Multi-coluna | Não |
| PDF Digital | Sim |
| PDF Escaneado | Não |

### DOC-005: matricula_simples.pdf

| Campo | Valor |
|-------|-------|
| Categoria | matriculas |
| Origem | Matrícula de Imóvel — Modelo |
| Tipo | Matrícula |
| Páginas | 2 |
| Tabelas | Não |
| Multi-coluna | Não |
| PDF Digital | Sim |
| PDF Escaneado | Não |

### DOC-006 a DOC-010: Placeholders

Documentos DOC-006 a DOC-010 são placeholders para documentos reais que serão adicionados futuramente:

- `jucesp_escaneado.pdf` — Para teste de OCR
- `contrato_multi_coluna.pdf` — Para teste de extração em colunas
- `acordao_completo.pdf` — Para teste de acórdão extenso
- `inventario_simples.pdf` — Para teste de inventário
- `inventario_tabelas.pdf` — Para teste de tabelas complexas

---

## 6. Resultados Preliminares

> **Status:** Aguardando execução do benchmark com documentos reais.

Os resultados serão preenchidos após a execução do benchmark.

---

## 7. Próximos Passos

1. **Adicionar documentos reais** às categorias.placeholder
2. **Executar benchmark** com todos os engines disponíveis
3. **Documentar problemas** encontrados usando o template
4. **Classificar problemas** conforme `PROBLEM_CLASSIFICATION.md`
5. **Priorizar correções** com base na severidade e frequência
6. **Avaliar necessidade** de novos engines (MinerU, OCR)

---

## 8. Decisões Técnicas

| Decisão | Justificativa |
|---------|---------------|
| Usar YAML para catálogo | Facilita edição manual e parsing |
| Separar benchmark do catálogo | Permite reutilização |
| Template por documento | Padrão consistente para análise |
| Classificação de problemas | Base para priorização |

---

## 9. Referências

- [ROADMAP.md](../ROADMAP.md) — Roadmap do projeto
- [ARCHITECTURE.md](../ARCHITECTURE.md) — Arquitetura do sistema
- [KNOWN_ISSUES.md](../KNOWN_ISSUES.md) — Problemas conhecidos
- [tests/laboratory/](../tests/laboratory/) — Código do laboratório

---

*Relatório gerado automaticamente pelo Laboratório de Casos Reais.*
*Última atualização: 2026-07-15*
