# PROJECT_STATE

## Visão Geral

| Campo | Valor |
|-------|-------|
| **Projeto** | EraserID |
| **Versão** | 3.0.0 |
| **Status** | Core Estabilizado — Pós-Validação em Produção |
| **Data Início** | 2025-01-01 |
| **Última Atualização** | 2026-07-15 |
| **Responsável** | VanglDev |

## Contexto Atual

EraserID é uma ferramenta desktop para conversão e anonimização documental. Versão 3.0.0 com núcleo estabilizado, validação de segurança para IA, e framework de qualidade.

### v3.0.0 — Estabilizada

- [x] Conversão para Markdown (PDF, DOCX, ODT, TXT, HTML)
- [x] Anonimização híbrida (Regex + spaCy + LegalContextRecognizer)
- [x] Detecção de 12+ tipos de entidade
- [x] LegalContextRecognizer para regras jurídicas
- [x] Exportação: Markdown, Markdown anonimizado, YAML
- [x] Interface profissional com drag & drop
- [x] 305 testes (100% passando)
- [x] Arquitetura de múltiplos motores
- [x] Pipeline unificada (Conversão → Regex → spaCy → LegalContext → Exportação)
- [x] Benchmark automatizado com métricas jurídicas
- [x] Comparador de Engines
- [x] Laboratório de Casos Reais
- [x] Sistema de Avaliação da Qualidade
- [x] Validation Engine para IA
- [x] Instrumentação DEBUG para anonimização
- [x] Build automático Windows (GitHub Actions)

### Fluxo Completo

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

### Componentes Principais

| Camada | Componente | Responsabilidade |
|--------|-----------|-----------------|
| Core | interfaces/ | Protocols (Connector, Exporter, Workflow) |
| Core | models/ | DocumentResult, AnonymizationState |
| Engines | engines/ | PyMuPDF, MarkItDown, Docling |
| Connectors | local/ | Regex, spaCy, LegalContextRecognizer |
| Exporters | src/exporters/ | Markdown, AnonymizedMarkdown, YAML |
| Registries | registries/ | Catálogos puros |
| Services | services/ | PipelineEngine, ProcessingService, EventBus |
| Quality | quality/ | QualityEvaluator, métricas de qualidade |
| Validation | validation/ | ValidationEngine, parecer de segurança |
| Benchmark | benchmark/ | Runner, Metrics, Report |

## Métricas

| Métrica | Valor | Meta |
|---------|-------|------|
| Testes Totais | 305 | - |
| Testes Passando | 305/305 | 100% |
| Engines Integrados | 3 | - |
| Tipos de Entidade | 12+ | - |
| Padrões Jurídicos | 19 | - |

## Engines de Conversão

| Engine | Status | Velocidade | Caracteres |
|--------|--------|------------|------------|
| PyMuPDF | ✅ Principal | 0.032s | 6,380 |
| Docling | ✅ Opcional | 9.379s | 6,599 |
| MarkItDown | ✅ Office | - | - |

## Módulos de Validação

| Módulo | Função |
|--------|--------|
| QualityEvaluator | Calcula métricas de qualidade (conversão, anonimização, NER) |
| ValidationEngine | Gera parecer de segurança para envio a IA |
| LegalContextRecognizer | Detecta entidades por contexto jurídico |

## Saída Padrão

Após cada processamento:

```
output/
├── documento.md              # Markdown original
├── documento_anon.md         # Markdown anonimizado
├── documento.yaml            # Mapping de anonimização
├── documento_quality.json    # Relatório de qualidade
└── documento_validation.json # Parecer de segurança
```

## Níveis de Validação

| Nível | Score | Significado |
|-------|-------|-------------|
| VERDE | 90-100 | Documento aparentemente seguro |
| AMARELO | 70-89 | Pequenas entidades remanescentes |
| LARANJA | 50-69 | Diversas entidades sensíveis |
| VERMELHO | 0-49 | NÃO recomendado para envio |

## Limitações Conhecidas

1. **NER limitado:** spaCy `pt_core_news_sm` tem recall baixo para nomes em textos jurídicos
2. **PDFs escaneados:** Requerem OCR (não implementado)
3. **Documentos complexos:** Layout multi-coluna pode gerar Markdown com baixa qualidade
4. **Revisão humana:** ValidationEngine é auxílio, não substitui revisão manual
5. **Legacy code:** Módulos `converters/`, `processors/`, `anonymizer/`, `exporters/` preservados mas não utilizados

## Dívida Técnica

1. **Módulos legados preservados** — `converters/`, `processors/`, `anonymizer/`, `exporters/` ainda existem
2. **Stub engines** — `OCREngine` e `MinerUEngine` são placeholders não funcionais
3. **Cobertura NER binária** — QualityEvaluator retorna 100% se qualquer entidade for detectada

## Lições Aprendidas

- LIL-007: spaCy complementa Regex para entidades textuais
- LIL-011: LegalContextRecognizer aumenta cobertura de anonimização
- LIL-012: QualityEvaluator fornece métricas objetivas
- LIL-013: ValidationEngine ajuda na decisão de envio a IA
- LIL-014: Instrumentação DEBUG facilita debug de anonimização

---

**Última atualização:** 2026-07-15
