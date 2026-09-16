# PROJECT_MEMORY

## Memória Permanente do Projeto

**Data de Criação:** 2026-07-07
**Última Atualização:** 2026-07-20
**Versão:** 1.0.0

---

## Objetivo

Este documento é a memória permanente do projeto. Toda Sprint deverá atualizar automaticamente este arquivo.

---

## Linha do Tempo

### 2025-01-01 - Início do Projeto

**Evento:** Criação do EraserID
**Descrição:** App desktop para anonimização documental
**Decisões:**
- Python + PySide6 como stack
- Processamento via PyMuPDF + markitdown
- Interface dark com design system próprio

### 2025-07-01 - v1.0.0-rc1

**Evento:** Release candidate
**Descrição:** Primeira versão candidata à publicação
**Funcionalidades:**
- Conversão PDF/DOCX/ODT/TXT/HTML → Markdown
- Anonimização CPF, CNPJ, e-mail, telefone, processo CNJ
- Geração YAML com mapeamento
- Interface desktop com Drag & Drop
- Build Windows via PyInstaller

### 2026-07-07 - Início Migração MétodoDev

**Evento:** Sprint 1 - Auditoria e Planejamento
**Descrição:** Migração para padrão MétodoDev
**Decisões:**
- Adotar MétodoDev como framework
- Arquitetura com interfaces e connectors
- Pipeline configurável
- MVVM na UI (sem Controllers)
- EventBus limitado a comunicação
- Capabilities para resolução de connectors
- Policies para decisões de processamento
- Registries como catálogos puros
- Manter todas as funcionalidades existentes

### 2026-07-20 - Sprint 3.1 — Auditoria de Conversão

**Evento:** Medição objetiva da qualidade
**Descrição:** Criar dataset de validação e medir onde conversão e anonimização falham
**Entregas:**
- Dataset `tests/laboratory/real_cases/` com 5 categorias documentais
- Script `run_audit.py` com métricas automatizadas
- Relatórios por documento (markdown, markdown_anon, conversion_report.json, summary.md)
- Ranking `REAL_CASES_REPORT.md` (pior para melhor)
**Resultados:**
- Formatação média: 79.9%
- Anonimização média: 66.7%
- Documento pior conversão: contrato_consultoria (66.7%)
- Top problema: spaCy não registrado no pipeline de produção

### 2026-07-20 - Sprint 3.2 — Correção Guiada por Evidências

**Evento:** Correção dos problemas encontrados na Sprint 3.1
**Descrição:** Corrigir exclusivamente os problemas medidos, sem novas funcionalidades
**Entregas:**
- `SpacyConnector` registrado no pipeline (`ui/app.py`)
- Heurísticas de markdown no `PyMuPDFConnector` (títulos, listas, numeração)
- Auditoria atualizada para usar pipeline completo
**Resultados:**
- Formatação média: 79.9% → **100.0%**
- Anonimização média: 66.7% → **88.8%**
- contrato_consultoria: 66.7% → **100.0%** (formatação)
- 278 testes passando, lint limpo

### 2026-07-20 - Sprint 3.3 — UX e Limpeza da Saída

**Evento:** Simplificação da experiência do usuário
**Descrição:** Saída limpa por padrão, diagnósticos opcionais
**Entregas:**
- Checkbox "Exportar diagnósticos" na UI (desmarcado por padrão)
- Diagnósticos salvos em `diagnostics/` subpasta (quality.json, validation.json)
- YAML desmarcado por padrão
- Nenhum JSON gerado no modo padrão
**Resultado:** Usuário final enxerga apenas `.md` e `_anon.md`

---

## Decisões Importantes

### DEC-001: MétodoDev como Framework

**Data:** 2026-07-07
**Contexto:** Projeto sem processo definido, 0% testes
**Decisão:** Adotar MétodoDev completamente
**Consequências:** Estrutura padronizada, testes obrigatórios
**Status:** Aceita

### DEC-002: Preservação de Funcionalidades

**Data:** 2026-07-07
**Contexto:** Migração não pode quebrar o que funciona
**Decisão:** Nenhuma remoção ou alteração durante Sprint 1
**Consequências:** Migração incremental e segura
**Status:** Aceita

### DEC-003: Interfaces sobre Implementações

**Data:** 2026-07-07
**Contexto:** Acoplamento direto com bibliotecas
**Decisão:** Criar interfaces (Protocol) para todos os módulos
**Consequências:** Substituição fácil, testes com mocks
**Status:** Proposta

### DEC-004: Anonimização em 3 Camadas

**Data:** 2026-07-20
**Contexto:** spaCy não estava integrado ao pipeline de produção
**Decisão:** Pipeline de anonimização: RegexConnector → SpacyConnector → LegalContextRecognizer
**Consequências:** Captura entidades regex (CPF, CNPJ...) + NER (pessoas, orgs, locais) + contexto jurídico
**Status:** Implementada

### DEC-005: Saída Limpa por Padrão

**Data:** 2026-07-20
**Contexto:** Usuário final não precisa de JSONs de diagnóstico
**Decisão:** Modo padrão gera apenas `.md` e `_anon.md`; diagnósticos em subpasta `diagnostics/` sob demanda
**Consequências:** UX simplificada, sem poluição visual na pasta de saída
**Status:** Implementada

---

## Problemas Encontrados

### PRB-001: Zero Testes

**Data:** 2026-07-07
**Descrição:** Projeto não possui nenhum arquivo de teste
**Impacto:** Qualidade não verificável, regressões silenciosas
**Solução:** TDD a partir da Sprint 2

### PRB-002: Acoplamento UI-Núcleo

**Data:** 2026-07-07
**Descrição:** main_window.py contém lógica de processamento
**Impacto:** Dificuldade de manutenção e teste
**Solução:** Refatoração incremental com interfaces

### PRB-003: Pipeline Rígido

**Data:** 2026-07-07
**Descrição:** Sequência fixa converter→anonimizar→exportar
**Impacto:** Impossível adicionar OCR ou serviços externos
**Solução:** Pipeline configurável (DECISION-004)

---

## Lições Aprendidas

### LIA-001: Testes São Investimento

**Data:** 2026-07-07
**Lição:** Código sem testes é dívida técnica de alto risco
**Ação:** TDD obrigatório a partir de agora

### LIA-002: Acoplamento Destrói Flexibilidade

**Data:** 2026-07-07
**Lição:** Importações diretas de bibliotecas impedem substituição
**Ação:** Sempre usar interfaces/abstrações

### LIA-003: UI Não é Lógica de Negócio

**Data:** 2026-07-07
**Lição:** Colocar processamento na UI dificulta manutenção
**Ação:** Separar responsabilidades desde o início

---

## Erros que Nunca Mais Devem Acontecer

### ERR-001: Deploy sem Testes

**Descrição:** Lançar funcionalidade sem cobertura de testes
**Prevenção:** Checklist de deploy obrigatório, TDD

### ERR-002: Acoplamento Direto

**Descrição:** Importar bibliotecas externas no núcleo
**Prevenção:** Interfaces e adapters desde o início

---

## Riscos Conhecidos

### Risco-001: Refatoração Quebra Funcionalidade

**Probabilidade:** Média
**Impacto:** Alto
**Mitigação:** Testes de regressão antes de cada mudança

### Risco-002: Perda de Motivação no Projeto

**Probabilidade:** Baixa
**Impacto:** Alto
**Mitigação:** Sprints curtas, entregas incrementais

---

## Métricas

| Métrica | Valor | Meta |
|---------|-------|------|
| Sprints Executadas | 4 | - |
| Decisões Registradas | 6 | - |
| Lições Aprendidas | 3 | - |
| Problemas Encontrados | 3 | - |
| Cobertura de Testes | 278 testes | 80% |
| Score Formatação | 100% | 90% |
| Score Anonimização | 88.8% | 90% |

---

## Atualizações

| Data | Autor | Descrição |
|------|-------|-----------|
| 2026-07-07 | MiMoCode | Criação do documento, Sprint 1 |
| 2026-07-20 | MiMoCode | Sprints 3.1, 3.2, 3.3 — Auditoria, correções, UX |

---

**IMPORTANTE:** Este documento NUNCA deve ser apagado ou substituído. Apenas adicionar novas entradas.
