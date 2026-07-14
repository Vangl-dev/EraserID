# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## Marcos Importantes

| Versão | Data | Marco |
|--------|------|-------|
| 1.0.0-rc1 | 2025-07-01 | Primeira Release Candidate |
| 1.0.0 | 2026-07-09 | Release Estável |
| 2.0.0 | 2026-07-14 | Arquitetura de Múltiplos Motores |

---

## [2.0.0] - 2026-07-14

Sprint 3.0.0 — Integração Experimental do Docling.

### Engines

- `DoclingEngine` integrado (`src/engines/docling_engine.py`)
- Benchmark automático com 3 engines: PyMuPDF, MarkItDown, Docling
- Métricas jurídicas: processos, CPFs, CNPJs, artigos, datas, valores

### Benchmark Resultados

- PyMuPDF: 0.032s, 6,380 caracteres — MAIS RÁPIDO
- Docling: 9.379s, 6,599 caracteres — MAIS CARACTERES
- Detecção de entidades: idêntica entre engines

### Testes

- 162 testes (100% passando)

---

## [1.2.1] - 2026-07-14

Sprint 1.2.1 — Unificação da Pipeline de Conversão e Anonimização.

### Arquitetura

- Pipeline unificada: Conversão → Regex → spaCy → Exportação
- `AnonymizationState` enum substitui booleano `anonymized`
- `PipelineEngine` orquestra conversão + anonimização em sequência
- Exportadores simplificados (apenas salvam conteúdo processado)

### Correções

- `AnonymizedMarkdownExporter` não aplica mais anonimização internamente
- `YAMLExporter` retorna `None` quando não há mapping (não lança exceção)

### Testes

- 146 testes (100% passando)
- Novos testes de integração: pipeline unificada, estados de anonimização

---

## [1.1.0] - 2026-07-14

Sprint 1.1.0 — Arquitetura de Motores de Conversão.

### Arquitetura

- Interface `ConversionEngine` criada (`src/engines/base.py`)
- `PyMuPDFEngine` implementado via delegação ao `PyMuPDFConnector`
- `MarkItDownEngine` implementado via delegação ao `MarkItDownConnector`
- `EngineRegistry` criado para gerenciar motores de conversão
- Placeholders: `MinerUEngine`, `OCREngine`

### Testes

- 28 novos testes para engines e registry
- 139 testes totais

### Documentação

- `docs/ENGINE_ARCHITECTURE.md` — guia de arquitetura dos motores

---

## [1.0.1] - 2026-07-14

Sprint 1.0.1 — Consolidação da Release.

### Documentação

- Documentação consolidada em docs/
- README.md atualizado com arquitetura completa
- CHANGELOG.md revisado e padronizado
- docs/PROJECT_STATE.md criado
- docs/LIMITACOES.md expandido com limitação de anonimização
- docs/ROADMAP_1.1.md revisado

### Organização

- Estrutura de diretórios verificada e documentada
- Módulos legados identificados (converters/, processors/, anonymizer/, exporters/)
- Código morto e imports não utilizados catalogados

### Testes

- 110 testes (105 unitários + 5 integração) — 100% passando

---

## [1.0.0] - 2026-07-09

Release estable da versão 1.0 do EraserID.

### Funcionalidades

- Conversão automática para Markdown
- Anonimização híbrida (Regex + spaCy NER)
- Detecção de: CPF, CNPJ, RG, OAB, Email, Telefone, Processo, Placas
- Detecção de: Nomes de pessoas, Empresas, Endereços (via spaCy)
- Processamento individual ou em lote
- Drag & Drop nativo
- Cópia direta para área de transferência
- Exportação: Markdown original, Markdown anonimizado, YAML
- Interface desktop com tema nativo Qt/KDE
- Persistência de configurações
- Funcionamento 100% offline

### Anonimização Híbrida

- Regex para dados estruturados (CPF, CNPJ, Email, etc.)
- spaCy NER para entidades textuais (Pessoas, Empresas, Locais)
- Sistema de exclusão para falsos positivos
- Estatísticas detalhadas de anonimização

### Correções

- Bug crítico: QTableWidgetItem import ausente
- Bug crítico: Configuração de exportação incompatível
- Bug crítico: Markdown anonimizado não era exportado

### Testes

- 105 testes unitários (100% passando)
- 5 testes de integração para exportação
- Cobertura: 72%

### Limitações Documentadas

- PDFs baseados em imagem exigem OCR
- PDFs com múltiplas colunas podem gerar Markdown desorganizado
- Documentos muito diagramados podem exigir motores especializados

---

## [1.0.0-rc2] - 2026-07-09

Sprint RC-1 — Auditoria Final da Release Candidate.

### Auditoria

- Auditoria funcional completa realizada
- Todos os fluxos principais validados
- Interface revisada e validada
- Checklist de regressão executado (8/8 funcionalidades OK)

### UX

- Tabela de resultados detalhada (Arquivo, Status, Tempo, Observações)
- Mensagens de erro amigáveis para usuário final
- Nota sobre estratégias de extração no diálogo "Sobre"
- Layout simplificado e profissional

### Ambiente

- Ambiente de desenvolvimento padronizado (VS Code + Ubuntu distrobox)
- Script run-dev.sh para inicialização rápida

### Testes

- 92 testes unitários (100% passando)
- Cobertura: 72%

### Pendências Identificadas

- 3 bugs médios (código morto)
- 5 melhorias futuras
- Nenhum bug crítico

---

## [1.2.0-rc1] - 2026-07-07

Sprint 5 — Consolidação da Nova Arquitetura.

### Arquitetura

- Workers migrados para usar ProcessingService exclusivamente
- Removida dependência de módulos legados (processors/, converters/, anonymizer/, exporters/)
- Adicionado DocumentValidator para detecção de documentos vazios/sem texto
- Pipeline Engine validado como único caminho de processamento

### Conectores

- Framework de connectors pronto para novas integrações
- Infrastructure para MinerU, OCR, NER preparada

### Testes

- 72 testes unitários (100% passando)
- Cobertura: 68%
- Novos testes: document_validator
