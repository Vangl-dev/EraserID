# Known Issues

## Issues Abertas

### ISSUE-005: Cobertura de Testes Abaixo da Meta

**Status:** Aberto
**Severidade:** Média
**Data Identificação:** 2026-07-07

**Descrição:**
Cobertura atual é 68%, abaixo da meta de 80%.

**Módulos com baixa cobertura:**
- `config/settings.py` (0%)
- `exporters/registries` (60%)
- `services/pipeline_engine.py` (0%)
- `services/processing_service.py` (0%)
- `workflows/base.py` (0%)

**Solução Planejada:**
Expandir testes na Sprint 4.

---

### ISSUE-006: Módulos Legados Preservados

**Status:** Aberto
**Severidade:** Baixa
**Data Identificação:** 2026-07-07

**Descrição:**
Módulos antigos (converters/, processors/, anonymizer/, exporters/) ainda existem para compatibilidade.

**Impacto:**
- Código duplicado
- Confusão potencial

**Solução Planejada:**
Remover após migração completa dos workers (Sprint 4).

---

### ISSUE-007: Workers Ainda Usam Pipeline Antigo

**Status:** Resolvido
**Severidade:** Média
**Data Resolução:** 2026-07-20

**Solução:**
Workers migrados para usar ProcessingService. Pipeline antigo mantido apenas para compatibilidade legada.

---

### ISSUE-008: Anonimização de PDF Preservando Layout

**Status:** Aberto
**Severidade:** Média
**Data Identificação:** 2026-07-07

**Descrição:**
A opção "Anonimizar antes do envio" não está disponível para processamento remoto enquanto não existir um mecanismo de anonimização de PDF que preserve integralmente o layout do documento.

**Impacto:**
- Usuários não podem anonimizar PDFs antes de enviar para serviços externos
- Dados sensíveis podem ser enviados sem anonimização prévia

**Solução Planejada:**
Implementar capability de anonimização de PDF preservando layout como funcionalidade futura da plataforma.

---

## Issues Resolvidas

### ISSUE-001: Zero Cobertura de Testes

**Status:** Resolvido
**Severidade:** Alta
**Data Resolução:** 2026-07-07

**Solução:**
Implementados 66 testes unitários com cobertura de 68%.

---

### ISSUE-002: Acoplamento UI-Núcleo

**Status:** Resolvido
**Severidade:** Média
**Data Resolução:** 2026-07-07

**Solução:**
Arquitetura Clean Architecture implementada com separação de camadas.

---

### ISSUE-003: Pipeline Rígido

**Status:** Resolvido
**Severidade:** Média
**Data Resolução:** 2026-07-07

**Solução:**
Pipeline configurável com workflows, capability resolver e policies.

---

## Issues Conhecidas (Sem Impacto)

### ISSUE-004: Caracteres Chineses em Docs

**Status:** Conhecido
**Severidade:** Baixa
**Ação:** Nenhuma (documentação do MétodoDev, não do EraserID)

---

### ISSUE-009: SpacyConnector Não Registrado no Pipeline

**Status:** Resolvido
**Severidade:** Alta
**Data Resolução:** 2026-07-20

**Solução:**
`SpacyConnector` registrado em `ui/app.py`. Pipeline de anonimização agora usa 3 camadas: Regex → spaCy → LegalContext.

---

### ISSUE-010: PyMuPDFConnector Sem Formatação Markdown

**Status:** Resolvido
**Severidade:** Média
**Data Resolução:** 2026-07-20

**Solução:**
Heurísticas de markdown implementadas: títulos (maiúsculas, padrão jurídico), listas, numeração.

---

## Atualizações

| Data | Issue | Status | Resolução |
|------|-------|--------|-----------|
| 2026-07-07 | ISSUE-001 | Resolvido | 66 testes, 68% cobertura |
| 2026-07-07 | ISSUE-002 | Resolvido | Clean Architecture |
| 2026-07-07 | ISSUE-003 | Resolvido | Workflows + CapabilityResolver |
| 2026-07-07 | ISSUE-005 | Aberto | Sprint 4 |
| 2026-07-07 | ISSUE-006 | Aberto | Sprint 4 |
| 2026-07-20 | ISSUE-007 | Resolvido | Workers migrados para ProcessingService |
| 2026-07-20 | ISSUE-009 | Resolvido | SpacyConnector registrado |
| 2026-07-20 | ISSUE-010 | Resolvido | Heurísticas markdown |

---

**Última atualização:** 2026-07-20
