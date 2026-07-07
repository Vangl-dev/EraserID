# PROJECT_STATE

## Visão Geral

| Campo | Valor |
|-------|-------|
| **Projeto** | EraserID |
| **Versão** | 1.2.0-rc1 |
| **Status** | Release Candidate (Fase 2 Iniciada) |
| **Data Início** | 2025-01-01 |
| **Última Atualização** | 2026-07-07 |
| **Responsável** | VanglDev |

## Contexto Atual

EraserID é uma plataforma de processamento documental desktop. Fase 1 (migração arquitetural) concluída. Fase 2 (plataforma de processamento) iniciada.

### Fase 1 — Concluída
- [x] Migração para Clean Architecture
- [x] Workers migrados para ProcessingService
- [x] DocumentValidator implementado
- [x] Framework de Connectors pronto
- [x] 72 testes, 68% cobertura

### Fase 2 — Em Andamento

#### Sprint 6 — MinerU Online
- [ ] Connector MinerU Online (remoto)
- [ ] Confirmação antes do envio
- [ ] Validação da arquitetura

#### Sprint 7 — Processamento Inteligente de PDFs
- [ ] Divisão automática de documentos grandes
- [ ] Recomposição de Markdown
- [ ] Barra de progresso e filas
- [ ] Tratamento de erros
- [ ] Identificação de PDFs sem texto

#### Sprint 8 — NER Jurídico
- [ ] Named Entity Recognition
- [ ] spaCy / GLiNER
- [ ] Regras para documentos brasileiros

#### Sprint 9 — Expansão do Ecossistema
- [ ] Novos connectors
- [ ] Documentação de extensão

### O que está bloqueado
- Nenhum bloqueio identificado

## Arquitetura

### Camadas

```
UI (MVVM) → Services → Resolver → Connectors → Core
                                       ↑
                                    Policies
                                       ↑
                                    Registries
```

### Componentes Principais

| Camada | Componente | Responsabilidade |
|--------|-----------|-----------------|
| Core | interfaces/ | Protocols (Connector, Exporter, Workflow, PipelineStep) |
| Core | models/ | DocumentResult, AnonymizationMapping |
| Core | capabilities.py | Capability Flag enum |
| Core | document_validator.py | Validação de documentos |
| Connectors | local/ | PyMuPDF, MarkItDown, Regex |
| Connectors | remote/ | MinerU Online (Sprint 6) |
| Exporters | exporters/ | Markdown, YAML |
| Workflows | workflows/ | Conversion, Anonymization, OCR |
| Registries | registries/ | Catálogos puros |
| Resolver | resolver/ | CapabilityResolver |
| Policies | policies/ | LocalPreference, RemoteProhibition, ConfirmationRequired |
| Services | services/ | PipelineEngine, ProcessingService, EventBus |
| Config | config/ | Settings |

## Métricas

| Métrica | Valor | Meta |
|---------|-------|------|
| Cobertura de Testes | 68% | 80% |
| Testes Unitários | 72 | - |
| Testes Passando | 72/72 | 100% |
| Lint Errors | 0 | 0 |
| Fases Concluídas | 1/2 | - |

## Lições Aprendidas

- LIL-001: Código funcional sem testes é débito técnico de alto risco
- LIL-002: Acoplamento direto com bibliotecas dificulta substituição
- LIL-003: UI que contém lógica de negócio é difícil de manter
- LIL-004: MVVM é natural no PySide6 (signals/slots)
- LIL-005: Capabilities desacoplam workflows de implementações
- LIL-006: Policies permitem configuração sem modificar código
- LIL-007: Connector Framework deve ser validado com caso real (MinerU)

---

**Última atualização:** 2026-07-07 por MiMoCode
