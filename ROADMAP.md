# ROADMAP

## Visão

Transformar o EraserID em uma plataforma de processamento documental modular, extensível e aderente ao padrão MétodoDev.

## Fase 1 — Migração Arquitetural (Concluída)

| Sprint | Status | Entregas |
|--------|--------|----------|
| Sprint 1 | ✅ | Auditoria, planejamento, arquitetura |
| Sprint 2 | ✅ | Migração arquitetural, interface KDE Breeze |
| Sprint 3 | ✅ | Estabilização, 66 testes, 68% cobertura |
| Sprint 4 | ✅ | Feature Freeze, validação completa |
| Sprint 5 | ✅ | Consolidação, workers migrados, DocumentValidator |

---

## Fase 2 — Plataforma de Processamento Documental

### Sprint 6 — MinerU Online

**Objetivo:** Implementar o primeiro connector remoto e validar a arquitetura completa.

#### Entregas
- [ ] Connector MinerU Online (remoto)
- [ ] Confirmação obrigatória antes do envio
- [ ] Comunicação via infraestrutura existente (Connector, CapabilityResolver, Policies, EventBus, ProcessingService)
- [ ] Testes de integração
- [ ] Validação da arquitetura para processamento remoto

#### Restrições
- Não criar atalhos ou implementações específicas para o MinerU
- Validar arquitetura, não apenas integrar serviço

---

### Sprint 7 — Processamento Inteligente de PDFs

**Objetivo:** Processamento avançado de PDFs com tratamento inteligente.

#### Entregas
- [ ] Divisão automática de documentos grandes
- [ ] Recomposição automática dos arquivos Markdown
- [ ] Barra de progresso granular
- [ ] Filas de processamento
- [ ] Tratamento de erros de processamento
- [ ] Identificação de PDFs sem texto pesquisável
- [ ] Mensagens claras ao usuário sobre necessidade de OCR

---

### Sprint 8 — NER para Documentos Jurídicos

**Objetivo:** Integração de Named Entity Recognition para documentos brasileiros.

#### Entregas
- [ ] Avaliar implementações (spaCy, GLiNER, outras)
- [ ] Connector NER desacoplado
- [ ] Regras específicas para documentos jurídicos nacionais
- [ ] Reconhecimento de nomes, entidades jurídicas, processos
- [ ] Testes com documentos reais

---

### Sprint 9 — Expansão do Ecossistema

**Objetivo:** Expandir connectors e validar extensibilidade.

#### Entregas
- [ ] Avaliar outros serviços de processamento documental
- [ ] Garantir que novas integrações não alterem o núcleo
- [ ] Documentação de como criar novos connectors
- [ ] Testes de integração para novos connectors

---

## Marcos Importantes

| Marco | Data | Status |
|-------|------|--------|
| v1.0.0-rc1 Lançado | 2025-07-01 | ✅ Concluído |
| Fase 1 Concluída | 2026-07-07 | ✅ Concluído |
| MinerU Online | - | Sprint 6 |
| PDF Inteligente | - | Sprint 7 |
| NER Jurídico | - | Sprint 8 |
| Expansão Ecossistema | - | Sprint 9 |

## Atualizações

| Data | Atualização |
|------|-------------|
| 2026-07-07 | Fase 1 concluída, Fase 2 planejada |
