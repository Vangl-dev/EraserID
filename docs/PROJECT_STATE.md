# PROJECT_STATE

## Visão Geral

| Campo | Valor |
|-------|-------|
| **Projeto** | EraserID |
| **Versão** | 1.0.0 |
| **Status** | Release Estável — Consolidação |
| **Data Início** | 2025-01-01 |
| **Última Atualização** | 2026-07-14 |
| **Responsável** | VanglDev |

## Contexto Atual

EraserID é uma ferramenta desktop para conversão e anonimização documental. Versão 1.0.0 estabilizada com anonimização híbrida (Regex + spaCy). Interface congelada, arquitetura definida, em fase de consolidação.

### v1.0.0 — Concluída

- [x] Conversão para Markdown (PDF, DOCX, ODT, TXT, HTML)
- [x] Anonimização híbrida (Regex + spaCy NER)
- [x] Detecção de 12+ tipos de entidade
- [x] Exportação: Markdown, Markdown anonimizado, YAML
- [x] Interface profissional com drag & drop
- [x] 110 testes (100% passando)
- [x] Documentação de limitações
- [x] Build automático Windows (GitHub Actions)
- [x] Ambiente de desenvolvimento padronizado

### v1.1.0 — Planejada

#### Múltiplos Motores de Conversão
- [ ] Arquitetura para múltiplos motores
- [ ] OCR opcional (Tesseract)
- [ ] Fallback automático

#### Melhorias na Anonimização
- [ ] Perfis de anonimização (Jurídico, Médico, etc.)
- [ ] Redução de falsos positivos
- [ ] Classificação de qualidade avançada

#### Funcionalidades Adicionais
- [ ] Histórico de processamento
- [ ] Integração MinerU (se viável)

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
| Core | interfaces/ | Protocols (Connector, Exporter, Workflow) |
| Core | models/ | DocumentResult, ConversionMetrics |
| Core | capabilities.py | Capability Flag enum |
| Core | document_validator.py | Validação + Classificação |
| Connectors | local/ | PyMuPDF, MarkItDown, Regex, spaCy |
| Exporters | exporters/ | Markdown, AnonymizedMarkdown, YAML |
| Workflows | workflows/ | Conversion, Anonymization |
| Registries | registries/ | Catálogos puros |
| Resolver | resolver/ | CapabilityResolver |
| Policies | policies/ | LocalPreference, RemoteProhibition |
| Services | services/ | PipelineEngine, ProcessingService, EventBus |

## Métricas

| Métrica | Valor | Meta |
|---------|-------|------|
| Testes Unitários | 105 | - |
| Testes Integração | 5 | - |
| Testes Passando | 110/110 | 100% |
| Cobertura de Testes | 72% | 80% |
| Entidades Detectadas | 12+ | - |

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

## Limitações Conhecidas

Ver `docs/LIMITACOES.md` para lista completa.

Resumo:
- PDFs baseados em imagem exigem OCR
- PDFs altamente diagramados podem gerar Markdown com baixa qualidade
- A qualidade da conversão depende da estrutura do PDF
- Anonimização é baseada em Regex + spaCy e sempre requer revisão humana

## Lições Aprendidas

- LIL-001: Código funcional sem testes é débito técnico de alto risco
- LIL-002: Acoplamento direto com bibliotecas dificulta substituição
- LIL-003: UI que contém lógica de negócio é difícil de manter
- LIL-004: MVVM é natural no PySide6 (signals/slots)
- LIL-005: Capabilities desacoplam workflows de implementações
- LIL-006: Policies permitem configuração sem modificar código
- LIL-007: spaCy complementa Regex para entidades textuais
- LIL-008: Configuração de exportação deve ser validada na pipeline

---

**Última atualização:** 2026-07-14
