# SECURITY

## Visão Geral

Este documento define práticas de segurança para o projeto EraserID.

## Regras Fundamentais

### NUNCA fazer
- ❌ Armazenar chaves em código fonte
- ❌ Committar arquivos `.env`
- ❌ Logar credenciais
- ❌ Compartilhar segredos por chat/email
- ❌ Enviar dados para serviços externos sem análise de privacidade

### SEMPRE fazer
- ✅ Usar variáveis de ambiente
- ✅ Usar `.env` (nunca committado)
- ✅ Validar todas as entradas
- ✅ Passar pelo Pipeline de Privacidade antes de envio externo

---

## Pipeline Obrigatório de Privacidade

**DECISION-012:** Nenhum Connector remoto poderá realizar comunicação com serviços externos sem passar obrigatoriamente pelo Pipeline de Privacidade.

### Ordem Obrigatória

```
Documento
    ↓
PrivacyAnalyzer
    ↓
Privacy Report (apenas quantidades)
    ↓
Janela de confirmação
    ↓
Decisão do usuário
    ↓
Connector remoto
```

### Regras
- Nenhum Connector poderá contornar esse fluxo
- A análise deve ocorrer antes de qualquer tentativa de envio
- O relatório deve mostrar apenas quantidades, não dados
- A confirmação deve ser explícita do usuário

---

## Princípio de Autonomia do Usuário

**DECISION-013:** O EraserID é uma ferramenta de apoio. A decisão de enviar ou não um documento para um serviço externo pertence exclusivamente ao usuário (advogado).

### Regras
- Nenhuma Policy deverá bloquear automaticamente o envio
- Policies controlam comportamento da aplicação, não decisão do usuário
- O Privacy Report informa dados identificados, sem emitir julgamento
- Nenhuma mensagem deverá sugerir que o documento "pode" ou "não pode" ser enviado
- A decisão pertence exclusivamente ao advogado

---

## Connectors Remotos

### Regras para Connectors Remotos
- Todo envio requer análise de privacidade prévia
- Todo envio requer confirmação do usuário
- O EraserID não controla política de retenção do serviço externo
- O documento original permanece inalterado no computador do usuário

### Capability Futura
**PDF Layout Preserving Anonymization** — anonimização de PDF preservando layout antes de envio. Enquanto não existir, a aplicação não sugerirá anonimização prévia para PDFs.

---

## Variáveis de Ambiente

### Arquivo .env.example
```bash
# Configurações da aplicação
# (Nenhuma variável de segurança necessária atualmente)
```

### .gitignore
```gitignore
.env
.env.local
.env.*.local
```

---

## Validação de Entrada

### Regras
- Validar todos os caminhos de arquivo recebidos
- Verificar extensões permitidas (.pdf, .docx, .odt, .txt, .html)
- Tratar exceções de arquivo não encontrado
- Limitar tamanho de processamento

---

## Logs Seguros

### O que Logar
- Nomes de arquivos processados
- Estatísticas de processamento
- Erros de processamento

### O que NÃO Logar
- Conteúdo de documentos
- Dados pessoais encontrados
- Caminhos completos do sistema

---

## Dependências

### Auditoria
```bash
# Verificar vulnerabilidades
pip audit

# Atualizar dependências
pip list --outdated
```

### Regras
- Atualizar dependências regularmente
- Verificar CVEs antes de atualizar
- Manter versões estáveis

---

## Checklist de Segurança

### Antes de Commit
- [ ] Não há credenciais expostas
- [ ] Não há dados sensíveis em logs
- [ ] Variáveis de ambiente estão em .gitignore

### Para Connectors Remotos
- [ ] Pipeline de Privacidade implementado
- [ ] Confirmação do usuário implementada
- [ ] Avisos de serviço externo presentes
- [ ] Avisos de retenção presentes

### Mensal
- [ ] Revisar dependências para vulnerabilidades
- [ ] Verificar permissões de acesso

---

## Referências

- [AI_CONSTITUTION.md](AI_CONSTITUTION.md)
- [DECISIONS.md](DECISIONS.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)

---

**Última atualização:** 2026-07-07
