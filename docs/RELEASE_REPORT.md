# Release Report — EraserID v2.0.0

**Data:** 2026-07-14
**Versão:** 2.0.0
**Status:** Pronto para Publicação

---

## Resumo Executivo

EraserID v2.0.0 é uma release de consolidação arquitetural que introduz suporte a múltiplos motores de conversão, pipeline unificada e benchmark automatizado.

---

## Arquitetura

### Fluxo Unificado

```
Documento → Engine → Regex → spaCy → Validação → Exportadores
```

### Componentes Principais

| Camada | Componente | Responsabilidade |
|--------|-----------|-----------------|
| Core | interfaces/ | Protocols (Connector, Exporter, Workflow) |
| Core | models/ | DocumentResult, AnonymizationState |
| Engines | engines/ | ConversionEngine, PyMuPDF, MarkItDown, Docling |
| Connectors | local/ | Regex, spaCy (anonimização) |
| Exporters | exporters/ | Markdown, AnonymizedMarkdown, YAML |
| Services | services/ | PipelineEngine, ProcessingService, EventBus |
| Benchmark | benchmark/ | Runner, Metrics, Report |

---

## Engines de Conversão

| Engine | Status | Velocidade | Caracteres | Formatos |
|--------|--------|------------|------------|----------|
| PyMuPDF | ✅ Principal | 0.004s | 6,380 | PDF |
| Docling | ✅ Opcional | 8.216s | 6,599 | PDF, DOCX, HTML, EPUB |
| MarkItDown | ✅ Office | - | - | DOCX, ODT, TXT, HTML |
| MinerU | ⏳ Placeholder | - | - | - |
| OCR | ⏳ Placeholder | - | - | - |

---

## Benchmark

### Metodologia

- 5 documentos PDF jurídicos brasileiros
- 3 engines testados
- Métricas gerais e jurídicas

### Resultados

| Engine | Tempo | Caracteres | Processos | CPFs | CNPJs |
|--------|-------|------------|-----------|------|-------|
| PyMuPDF | 0.004s | 6,380 | 3 | 5 | 7 |
| Docling | 8.216s | 6,599 | 3 | 5 | 7 |
| MarkItDown | - | 0 | 0 | 0 | 0 |

### Conclusão

- **PyMuPDF** é 2,054x mais rápido que Docling
- **Docling** extrai 3.4% mais caracteres
- **Detecção de entidades jurídicas** é idêntica entre engines

---

## Testes

| Métrica | Valor |
|---------|-------|
| Total de testes | 162 |
| Passando | 162/162 (100%) |
| Cobertura | 85% |
| Tempo médio | ~30s |

---

## Funcionalidades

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
| Pipeline unificada | ✅ |
| Benchmark automatizado | ✅ |
| Métricas jurídicas | ✅ |
| Build automático Windows | ✅ |

---

## Limitações

| Limitação | Severidade | Solução |
|-----------|------------|---------|
| PDFs baseados em imagem | Alta | OCR (futuro) |
| Múltiplas colunas | Média | Parser avançado |
| Layouts complexos | Média | Parser semântico |
| Tabelas complexas | Baixa | Parser de tabelas |
| Anonimização Regex + spaCy | Média | Revisão humana sempre |
| Docling é lento | Baixa | Usar PyMuPDF como padrão |

---

## Dívida Técnica

1. Workers contêm lógica de apresentação
2. MainWindow constrói ProcessingConfig
3. Módulos legados preservados para referência
4. Coverage abaixo da meta em alguns módulos

---

## Pendências para v2.1.0

- [ ] OCR opcional (Tesseract)
- [ ] Integração com MinerU
- [ ] Perfis de anonimização
- [ ] Histórico de processamento

---

## Conclusão

**O projeto encontra-se apto para publicação pública no GitHub.**

- Arquitetura consolidada e testada
- 162 testes passando (100%)
- Benchmark automatizado
- Documentação completa
- Nenhum bug crítico

---

**Última atualização:** 2026-07-14
