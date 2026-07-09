# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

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
