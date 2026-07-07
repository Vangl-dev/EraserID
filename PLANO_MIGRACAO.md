# PLANO DE MIGRAÇÃO

## Migração EraserID → Padrão MétodoDev

**Data de Criação:** 2026-07-07
**Versão:** 1.0.0
**Status:** Aguardando Aprovação
**Autor:** MiMoCode

---

## 1. Inventário da Estrutura Atual

```
EraserID/
├── main.py                          # Ponto de entrada (24 linhas)
├── app_info.py                      # Metadados (6 linhas)
├── run.sh                           # Script de execução (4 linhas)
├── requirements.txt                 # Dependências (26 linhas)
├── .gitignore                       # Ignorados (13 linhas)
├── README.md                        # Documentação (147 linhas)
├── CHANGELOG.md                     # Histórico (40 linhas)
├── eraserid.desktop                 # Atalho Linux
├── ui/
│   ├── main_window.py               # Janela principal (544 linhas)
│   ├── components.py                # Widgets (312 linhas)
│   ├── design_system.py             # Design tokens (45 linhas)
│   └── workers.py                   # QThread workers (190 linhas)
├── converters/
│   ├── __init__.py                  # Vazio
│   └── converter.py                 # Conversão (96 linhas)
├── processors/
│   ├── __init__.py                  # Vazio
│   └── processor.py                 # Pipeline (51 linhas)
├── anonymizer/
│   ├── __init__.py                  # Vazio
│   ├── anonymizer.py                # Anonimização (41 linhas)
│   └── patterns.py                  # Regex (20 linhas)
├── exporters/
│   ├── __init__.py                  # Vazio
│   └── yaml_export.py               # YAML (42 linhas)
├── resources/
│   ├── __init__.py                  # resource_path (13 linhas)
│   ├── icon.png                     # Ícone
│   └── icon256.png                  # Ícone grande
├── packaging/
│   ├── windows/                     # PyInstaller
│   ├── flatpak/                     # Flatpak
│   └── linux/                       # Atalho e scripts
├── build/                           # Build artifacts (ignorado)
├── dist/                            # Distribuição (ignorado)
├── output/                          # Saída (ignorado)
└── .github/
    └── workflows/
        └── build-windows.yml        # CI/CD Windows
```

**Total:** 16 arquivos Python (~1.250 linhas), 2 arquivos .md, configs e assets

---

## 2. Estrutura Final Proposta

```
EraserID/
├── src/
│   ├── __init__.py
│   ├── core/                       # Puro: sem dependências externas
│   │   ├── __init__.py
│   │   ├── interfaces/             # Protocols
│   │   │   ├── __init__.py
│   │   │   ├── connector.py        # O que um connector faz
│   │   │   ├── exporter.py         # O que um exporter faz
│   │   │   ├── workflow.py         # O que um workflow faz
│   │   │   └── pipeline.py         # O que o pipeline step faz
│   │   ├── models/                 # Dataclasses imutáveis
│   │   │   ├── __init__.py
│   │   │   ├── document.py         # DocumentResult
│   │   │   └── mapping.py          # AnonymizationMapping
│   │   └── capabilities.py        # Capability Flag enum
│   │
│   ├── connectors/                 # Conexões com fontes de processamento
│   │   ├── __init__.py
│   │   ├── local/
│   │   │   ├── __init__.py
│   │   │   ├── pymupdf_connector.py
│   │   │   ├── markitdown_connector.py
│   │   │   └── regex_connector.py
│   │   └── remote/                 # Futuro
│   │       ├── __init__.py
│   │       └── mistral_connector.py
│   │
│   ├── adapters/                   # Normalização de resultados
│   │   ├── __init__.py
│   │   ├── pdf_adapter.py
│   │   ├── markdown_adapter.py
│   │   └── anonymization_adapter.py
│   │
│   ├── exporters/                  # Geração de saída
│   │   ├── __init__.py
│   │   ├── markdown_exporter.py
│   │   └── yaml_exporter.py
│   │
│   ├── workflows/                  # Sequências de etapas
│   │   ├── __init__.py
│   │   ├── base.py                 # WorkflowStep protocol
│   │   ├── conversion.py
│   │   ├── anonymization.py
│   │   ├── ocr.py
│   │   └── external_service.py
│   │
│   ├── registries/                 # Catálogos de implementações
│   │   ├── __init__.py
│   │   ├── connector_registry.py
│   │   ├── workflow_registry.py
│   │   └── exporter_registry.py
│   │
│   ├── resolver/                   # Resolução baseada em capabilities
│   │   ├── __init__.py
│   │   ├── capability_resolver.py
│   │   └── policy_engine.py
│   │
│   ├── policies/                   # Regras de processamento
│   │   ├── __init__.py
│   │   ├── base.py                 # Policy protocol
│   │   ├── local_preference.py
│   │   ├── remote_prohibition.py
│   │   ├── confirmation_required.py
│   │   └── policy_registry.py
│   │
│   ├── services/                   # Orquestração
│   │   ├── __init__.py
│   │   ├── pipeline_engine.py      # Executa workflows
│   │   ├── processing_service.py   # Service layer
│   │   └── event_bus.py            # Notificações (comunicação apenas)
│   │
│   └── config/
│       ├── __init__.py
│       └── settings.py
│
├── ui/                             # Apresentação (MVVM)
│   ├── __init__.py
│   ├── app.py                      # Bootstrap
│   ├── main_window.py              # Router entre views
│   ├── views/                      # Telas
│   │   ├── __init__.py
│   │   ├── home_view.py
│   │   ├── processing_view.py
│   │   └── results_view.py
│   ├── viewmodels/                 # Estado + lógica UI
│   │   ├── __init__.py
│   │   ├── home_viewmodel.py
│   │   ├── processing_viewmodel.py
│   │   └── results_viewmodel.py
│   ├── dialogs/
│   │   ├── __init__.py
│   │   ├── about_dialog.py
│   │   └── error_dialog.py
│   ├── widgets/
│   │   ├── __init__.py
│   │   ├── drop_area.py
│   │   ├── card_widget.py
│   │   ├── buttons.py
│   │   ├── status_bar.py
│   │   ├── stats_widget.py
│   │   ├── queue_widget.py
│   │   ├── details_widget.py
│   │   └── progress_widget.py
│   ├── design_system/
│   │   ├── __init__.py
│   │   ├── colors.py
│   │   ├── typography.py
│   │   ├── spacing.py
│   │   └── theme.py
│   └── resources/
│       ├── __init__.py
│       ├── icons/
│       └── resource_path.py
│
├── tests/
│   ├── __init__.py
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_pymupdf_connector.py
│   │   ├── test_markitdown_connector.py
│   │   ├── test_regex_connector.py
│   │   ├── test_markdown_exporter.py
│   │   ├── test_yaml_exporter.py
│   │   ├── test_capability_resolver.py
│   │   ├── test_policy_engine.py
│   │   ├── test_pipeline_engine.py
│   │   └── test_workflows.py
│   ├── integration/
│   │   ├── __init__.py
│   │   └── test_full_pipeline.py
│   ├── fixtures/
│   │   ├── sample.pdf
│   │   ├── sample.docx
│   │   ├── sample.txt
│   │   └── sample.html
│   └── conftest.py
│
├── docs/
├── resources/
│   ├── __init__.py
│   ├── icon.png
│   └── icon256.png
├── packaging/
│   ├── windows/
│   ├── flatpak/
│   └── linux/
├── main.py
├── app_info.py
├── run.sh
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
├── .env.example
├── README.md
├── CHANGELOG.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── PROJECT_STATE.md
├── DECISIONS.md
├── PROJECT_MEMORY.md
├── AI_INSTRUCTIONS.md
├── TESTING.md
├── SECURITY.md
├── RECOVERY.md
├── KNOWN_ISSUES.md
├── DATA_SOURCES.md
└── PLANO_MIGRACAO.md
```

---

## 3. Justificativa Técnica para Cada Alteração

### 3.1 Criação de `src/core/`
**Por quê:** Camada pura que define interfaces e modelos. Zero dependências externas. Todo o sistema depende do core, nunca o contrário.

### 3.2 Criação de `src/connectors/`
**Por quê:** Connectors encapsulam dependências tecnológicas (PyMuPDF, markitdown, APIs externas). Substituição = novo connector, sem modificar núcleo.

### 3.3 Criação de `src/adapters/`
**Por quê:** Normalizam resultados de connectors para o formato interno. Separados dos connectors para permitir múltiplas implementações de normalização.

### 3.4 Criação de `src/exporters/`
**Por quê:** Geração de saída (Markdown, YAML, JSON futuramente). Cada exporter é independente e testável.

### 3.5 Criação de `src/workflows/`
**Por quê:** Definem sequências de etapas declarativamente. Workflows declaram capabilities, não dependem de connectors específicos.

### 3.6 Criação de `src/registries/`
**Por quê:** Catálogos puros de implementações disponíveis. Facilitam descoberta automática e testes com mocks.

### 3.7 Criação de `src/resolver/`
**Por quê:** CapabilityResolver combina capabilities do workflow + policies do sistema para encontrar o melhor connector. Separa resolução de catalogação.

### 3.8 Criação de `src/policies/`
**Por quê:** Regras configuráveis de processamento (preferência local, proibição remota, confirmação). Desacopladas de workflows e connectors.

### 3.9 Criação de `src/services/`
**Por quê:** Orquestração de alto nível. PipelineEngine executa workflows, ProcessingService é o ponto de entrada único, EventBus comunica notificações.

### 3.10 Criação de `src/config/`
**Por quê:** Configuração centralizada evita hardcoding. Uma única fonte de verdade para settings.

### 3.11 Reorganização de `ui/` (MVVM)
**Por quê:** Views observam ViewModels via signals/slots (padrão PySide6). Controllers são redundantes — MVVM é mais enxuto e natural.

### 3.12 Criação de `tests/`
**Por quê:** Obrigação do MétodoDev. TDD garante qualidade e previne regressões.

### 3.13 Criação de `requirements-dev.txt`
**Por quê:** Separar dependências de produção de dependências de desenvolvimento (pytest, ruff, etc.).

### 3.14 Documentação MétodoDev
**Por quê:** Obrigação do framework. Garante rastreabilidade, comunicação e qualidade.

---

## 4. Ordem de Execução

### Etapa 1: Backup e Preparação
1. Criar branch `feat/sprint-1-metododev`
2. Criar backup completo do estado atual
3. Verificar que todos os arquivos estão commitados

### Etapa 2: Criação da Estrutura de Pastas
1. Criar `src/core/interfaces/`
2. Criar `src/core/models/`
3. Criar `src/connectors/local/`
4. Criar `src/connectors/remote/`
5. Criar `src/adapters/`
6. Criar `src/exporters/`
7. Criar `src/workflows/`
8. Criar `src/registries/`
9. Criar `src/resolver/`
10. Criar `src/policies/`
11. Criar `src/services/`
12. Criar `src/config/`
13. Criar `tests/unit/`
14. Criar `tests/integration/`
15. Criar `tests/fixtures/`
16. Criar `ui/views/`
17. Criar `ui/viewmodels/`
18. Criar `ui/dialogs/`
19. Criar `ui/widgets/`
20. Criar `ui/design_system/`
21. Criar `ui/resources/`

### Etapa 3: Definição de Interfaces e Modelos
1. Criar `src/core/interfaces/connector.py` (Protocol)
2. Criar `src/core/interfaces/exporter.py` (Protocol)
3. Criar `src/core/interfaces/workflow.py` (Protocol)
4. Criar `src/core/interfaces/pipeline.py` (Protocol PipelineStep)
5. Criar `src/core/models/document.py` (DocumentResult)
6. Criar `src/core/models/mapping.py` (AnonymizationMapping)
7. Criar `src/core/capabilities.py` (Capability Flag enum)

### Etapa 4: Implementação de Connectors
1. Criar `src/connectors/local/pymupdf_connector.py` (migrar de converters)
2. Criar `src/connectors/local/markitdown_connector.py` (migrar de converters)
3. Criar `src/connectors/local/regex_connector.py` (migrar de anonymizer)

### Etapa 5: Implementação de Adapters
1. Criar `src/adapters/pdf_adapter.py`
2. Criar `src/adapters/markdown_adapter.py`
3. Criar `src/adapters/anonymization_adapter.py`

### Etapa 6: Implementação de Exporters
1. Criar `src/exporters/markdown_exporter.py` (extraído de converter.py)
2. Criar `src/exporters/yaml_exporter.py` (migrar de exporters/)

### Etapa 7: Registries (Catálogos)
1. Criar `src/registries/connector_registry.py`
2. Criar `src/registries/workflow_registry.py`
3. Criar `src/registries/exporter_registry.py`

### Etapa 8: Policies
1. Criar `src/policies/base.py` (Policy protocol)
2. Criar `src/policies/local_preference.py`
3. Criar `src/policies/remote_prohibition.py`
4. Criar `src/policies/confirmation_required.py`
5. Criar `src/policies/policy_engine.py`

### Etapa 9: Resolver
1. Criar `src/resolver/capability_resolver.py`

### Etapa 10: Services
1. Criar `src/services/event_bus.py`
2. Criar `src/services/pipeline_engine.py`
3. Criar `src/services/processing_service.py`

### Etapa 11: Configuração
1. Criar `src/config/settings.py`

### Etapa 12: Workflows
1. Criar `src/workflows/base.py` (WorkflowStep)
2. Criar `src/workflows/conversion.py`
3. Criar `src/workflows/anonymization.py`
4. Criar `src/workflows/ocr.py` (placeholder)

### Etapa 13: UI (MVVM)
1. Criar `ui/app.py` (bootstrap)
2. Criar `ui/main_window.py` (router)
3. Migrar widgets para `ui/widgets/`
4. Criar `ui/views/` (home, processing, results)
5. Criar `ui/viewmodels/` (home, processing, results)
6. Migrar AboutDialog para `ui/dialogs/`
7. Migrar design_system para `ui/design_system/`
8. Criar `ui/resources/`

### Etapa 9: Configuração de Testes
1. Criar `tests/conftest.py`
2. Criar fixtures de teste
3. Criar testes unitários para cada módulo
4. Criar testes de integração para o pipeline
5. Configurar cobertura mínima

### Etapa 10: Configuração de Lint
1. Criar `pyproject.toml` ou `ruff.toml`
2. Criar `requirements-dev.txt`
3. Verificar lint passando

### Etapa 11: Atualização de Documentação
1. Atualizar `README.md`
2. Atualizar `CHANGELOG.md`
3. Atualizar `PROJECT_STATE.md`
4. Atualizar `ROADMAP.md`
5. Verificar todos os links internos

### Etapa 12: Validação Final
1. Rodar todos os testes
2. Rodar lint
3. Verificar que a aplicação inicia corretamente
4. Verificar que todas as funcionalidades funcionam
5. Preencher checklist de validação

---

## 5. Impactos Esperados

### Positivos
- **Qualidade:** Testes automatizados garantem confiabilidade
- **Manutenibilidade:** Código organizado e documentado
- **Extensibilidade:** Novas funcionalidades sem modificar o núcleo
- **Substitibilidade:** Bibliotecas podem ser trocadas facilmente
- **Rastreabilidade:** Decisões documentadas, histórico preservado

### Negativos (Temporários)
- **Velocidade inicial:** Migração consome tempo
- **Complexidade:** Mais arquivos e pastas para gerenciar
- **Curva de aprendizado:** Equipe precisa entender a nova estrutura

### Mitigações
- Migração incremental (não Big Bang)
- Testes antes e depois de cada movimentação
- Documentação clara da nova estrutura

---

## 6. Estratégia de Rollback

### Rollback por Etapa
Cada etapa da migração pode ser revertida individualmente:

```bash
# Reverter última etapa
git revert HEAD

# Reverter para estado anterior
git checkout <commit-hash> -- <arquivo>

# Reverter tudo
git reset --hard <commit-hash-inicial>
```

### Rollback Completo
Se a migração falhar completamente:

1. Identificar último commit funcional
2. Criar branch `rollback/sprint-1`
3. Resetar para o commit funcional
4. Forçar push (após aprovação)
5. Documentar motivo do rollback

### Pré-requisitos para Rollback
- Backup antes de cada etapa
- Commits granulares (uma etapa = um commit)
- Testes de regressão em cada etapa

---

## 7. Riscos Identificados

### Risco 1: Quebra de Funcionalidade
**Probabilidade:** Média
**Impacto:** Alto
**Mitigação:**
- Testes de regressão antes e depois de cada movimentação
- Branch dedicada para a migração
- Review cuidadoso

### Risco 2: Perda de Arquivos
**Probabilidade:** Baixa
**Impacto:** Crítico
**Mitigação:**
- Backup completo antes de iniciar
- Commits frequentes
- Git como backup

### Risco 3: Imports Quebrados
**Probabilidade:** Alta
**Impacto:** Médio
**Mitigação:**
- Atualizar todos os imports após movimentação
- Rodar testes imediatamente
- Lint auxilia na detecção

### Risco 4: Configuração de Testes
**Probabilidade:** Média
**Impacto:** Médio
**Mitigação:**
- Começar com testes simples
- Configurar pytest antes de criar testes
- Documentar configuração

### Risco 5: UI Quebrada
**Probabilidade:** Média
**Impacto:** Alto
**Mitigação:**
- Mover UI por último
- Testar visualmente após cada mudança
- Manter funcionalidade existente

---

### 8.1 Dependências entre Etapas

```
Etapa 1 (Backup) ──→ Etapa 2 (Estrutura)
                          │
                          ▼
                    Etapa 3 (Interfaces + Models)
                          │
              ┌───────────┼───────────┐
              ▼           ▼           ▼
        Etapa 4       Etapa 5      Etapa 6
        (Connectors)  (Adapters)   (Exporters)
              │           │           │
              └───────────┼───────────┘
                          ▼
                    Etapa 7 (Registries)
                          │
                          ▼
                    Etapa 8 (Policies)
                          │
                          ▼
                    Etapa 9 (Resolver) ←── Etapa 7, 8
                          │
                          ▼
                    Etapa 10 (Services) ←── Etapa 3, 9
                          │
                          ▼
                    Etapa 11 (Config)
                          │
                          ▼
                    Etapa 12 (Workflows) ←── Etapa 3, 7
                          │
                          ▼
                    Etapa 13 (UI) ←── Etapa 10, 12
                          │
                          ▼
                    Testes + Validação
```

### 8.2 Dependências Críticas
- **Interfaces** devem existir antes de qualquer implementação
- **Capabilities** devem existir antes de connectors e workflows
- **Registries** precisam de interfaces para catalogar
- **Policies** precisam de interfaces para avaliar
- **Resolver** combina registries + policies
- **Services** orquestram tudo
- **UI** é a última a ser migrada (depende de services)

---

## Aprovação

Este plano está aguardando aprovação do desenvolvedor antes de qualquer implementação.

**Aprovado por:** ________________
**Data:** ________________
**Observações:** ________________

---

**Última atualização:** 2026-07-07
