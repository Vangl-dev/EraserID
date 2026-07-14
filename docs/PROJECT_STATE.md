# PROJECT_STATE

## Visão Geral

| Campo | Valor |
|-------|-------|
| **Projeto** | EraserID |
| **Versão** | 2.0.0 |
| **Status** | Release Estável — Arquitetura Consolidada |
| **Data Início** | 2025-01-01 |
| **Última Atualização** | 2026-07-14 |
| **Responsável** | VanglDev |

## Contexto Atual

EraserID é uma ferramenta desktop para conversão e anonimização documental. Versão 2.0.0 com arquitetura de múltiplos motores consolidada, pipeline unificada e benchmark automatizado.

### v2.0.0 — Concluída

- [x] Conversão para Markdown (PDF, DOCX, ODT, TXT, HTML)
- [x] Anonimização híbrida (Regex + spaCy NER)
- [x] Detecção de 12+ tipos de entidade
- [x] Exportação: Markdown, Markdown anonimizado, YAML
- [x] Interface profissional com drag & drop
- [x] 162 testes (100% passando)
- [x] Arquitetura de múltiplos motores
- [x] Pipeline unificada (Conversão → Regex → spaCy → Exportação)
- [x] Docling integrado experimentalmente
- [x] Benchmark automatizado com métricas jurídicas
- [x] Build automático Windows (GitHub Actions)
- [x] Ambiente de desenvolvimento padronizado

### v2.1.0 — Planejada

#### Motores de Conversão
- [ ] MinerU integrado (se viável)
- [ ] OCR opcional (Tesseract)
- [ ] Fallback automático entre engines

#### Melhorias na Anonimização
- [ ] Perfis de anonimização (Jurídico, Médico, etc.)
- [ ] Redução de falsos positivos
- [ ] Classificação de qualidade avançada

#### Funcionalidades Adicionais
- [ ] Histórico de processamento

### O que está bloqueado
- Nenhum bloqueio identificado

## Arquitetura

### Camadas

```
UI (MVVM) → ProcessingService → PipelineEngine → Connectors → Core
                                        ↓
                                   Exporters
```

### Fluxo Unificado

```
Documento
    ↓
Conversão (PyMuPDF / MarkItDown / Docling)
    ↓
Regex (CPF, CNPJ, Email, etc.)
    ↓
spaCy (Nomes, Empresas, Locais)
    ↓
Validação (DocumentValidator)
    ↓
Exportadores (MD, MD_anon, YAML)
```

### Componentes Principais

| Camada | Componente | Responsabilidade |
|--------|-----------|-----------------|
| Core | interfaces/ | Protocols (Connector, Exporter, Workflow) |
| Core | models/ | DocumentResult, AnonymizationState |
| Core | capabilities.py | Capability Flag enum |
| Engines | engines/ | ConversionEngine, PyMuPDF, MarkItDown, Docling |
| Connectors | local/ | Regex, spaCy (anonimização) |
| Exporters | exporters/ | Markdown, AnonymizedMarkdown, YAML |
| Registries | registries/ | Catálogos puros |
| Resolver | resolver/ | CapabilityResolver |
| Policies | policies/ | LocalPreference, RemoteProhibition |
| Services | services/ | PipelineEngine, ProcessingService, EventBus |
| Benchmark | benchmark/ | Runner, Metrics, Report |

## Métricas

| Métrica | Valor | Meta |
|---------|-------|------|
| Testes Totais | 162 | - |
| Testes Passando | 162/162 | 100% |
| Cobertura de Testes | 85% | 80% |
| Engines Integrados | 3 | - |
| Entidades Detectadas | 12+ | - |

## Engines de Conversão

| Engine | Status | Velocidade | Caracteres |
|--------|--------|------------|------------|
| PyMuPDF | ✅ Principal | 0.032s | 6,380 |
| Docling | ✅ Opcional | 9.379s | 6,599 |
| MarkItDown | ✅ Office | - | - |
| MinerU | ⏳ Placeholder | - | - |
| OCR | ⏳ Placeholder | - | - |

## Funcionalidades Entregues

| Funcionalidade | Status |
|----------------|--------|
| Conversão para Markdown | ✅ |
| Anonimização Regex (CPF, CNPJ, etc.) | ✅ |
| Anonimização spaCy (Nomes, Empresas, Locais) | ✅ |
| Exportação Markdown original | ✅ |
| Exportação Markdown anonimizado | ✅ |
| Exportação YAML | ✅ |
| Drag & Drop | ✅ |
| Processamento em lote | ✅ |
| Persistência de configurações | ✅ |
| Mensagens de erro amigáveis | ✅ |
| Classificação de qualidade | ✅ |
| Métricas de conversão | ✅ |
| Pipeline unificada | ✅ |
| Benchmark automatizado | ✅ |
| Métricas jurídicas | ✅ |

## Limitações Conhecidas

Ver `docs/LIMITACOES.md` para lista completa.

Resumo:
- PDFs baseados em imagem exigem OCR
- PDFs altamente diagramados podem gerar Markdown com baixa qualidade
- A qualidade da conversão depende da estrutura do PDF
- Anonimização é baseada em Regex + spaCy e sempre requer revisão humana
- Docling é 293x mais lento que PyMuPDF

## Dívida Técnica Conhecida

1. **Workers contêm lógica de apresentação** — `_to_dict()` em `WorkerArquivo` filtra resultados baseado em config
2. **MainWindow constrói ProcessingConfig** — Config de processamento é criada na UI, não no service
3. **Módulos legados preservados** — `converters/`, `processors/`, `anonymizer/`, `exporters/` ainda existem para referência
4. **Coverage abaixo da meta** — 85% (meta: 80%) — módulos com 0%: `config/settings.py`, `workflows/base.py`

## Lições Aprendidas

- LIL-001: Código funcional sem testes é débito técnico de alto risco
- LIL-002: Acoplamento direto com bibliotecas dificulta substituição
- LIL-003: UI que contém lógica de negócio é difícil de manter
- LIL-004: MVVM é natural no PySide6 (signals/slots)
- LIL-005: Capabilities desacoplam workflows de implementações
- LIL-006: Policies permitem configuração sem modificar código
- LIL-007: spaCy complementa Regex para entidades textuais
- LIL-008: Configuração de exportação deve ser validada na pipeline
- LIL-009: Benchmark automatizado permite decisões baseadas em dados
- LIL-010: Arquitetura de múltiplos motores valida extensibilidade

---

**Última atualização:** 2026-07-14
