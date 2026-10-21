# AI_INSTRUCTIONS.md

## Instruções para Inteligência Artificial

**Projeto:** EraserID
**Versão:** 1.0.0
**Última Atualização:** 2026-07-07

---

## Contexto do Projeto

### O que é
EraserID é um aplicativo desktop para conversão e anonimização documental, voltado à preparação de arquivos para IA, RAG e compartilhamento seguro.

### Objetivo
Permitir que usuários convertam documentos (PDF, DOCX, ODT, TXT, HTML) para Markdown, anonimizando dados sensíveis e gerando mapeamentos para rastreabilidade.

### Público-alvo
- Profissionais de dados e IA que precisam preparar documentos para RAG
- Advogados e departamentos jurídicos que compartilham documentos anonimizados
- Qualquer profissional que precise converter e anonimizar documentos

---

## Regras para a IA

### Geral
1. **SEGUIR** AI_CONSTITUTION.md em todos os momentos
2. **PERGUNTAR** quando houver dúvida
3. **DOCUMENTAR** decisões significativas em DECISIONS.md
4. **RESPEITAR** a estrutura de pastas do projeto
5. **ATUALIZAR** PROJECT_MEMORY.md a cada sprint

### Código
1. **SEGUIR** padrões de código do projeto
2. **TESTAR** enquanto desenvolve (TDD)
3. **COMMITAR** com mensagens semânticas
4. **NÃO COMMITAR** sem testes passando
5. **RODAR** lint (ruff) antes de commitar

### Testes (Obrigatório)
1. **TDD** sempre que possível
2. **TODA feature** nova deve ter testes
3. **TODA correção** de bug deve ter teste de regressão
4. **NENHUMA sprint** é concluída sem testes
5. **NENHUM deploy** sem todos os testes aprovados
6. **Cobertura mínima:** 80% unitários, 60% integração

### Documentação
1. **ATUALIZAR** README.md quando necessário
2. **ATUALIZAR** CHANGELOG.md para mudanças significativas
3. **REGISTRAR** decisões em DECISIONS.md
4. **DOCUMENTAR** lições aprendidas em PROJECT_MEMORY.md
5. **ATUALIZAR** PROJECT_STATE.md ao final de cada sprint

### Ações Proibidas
1. **NUNCA** remover funcionalidades existentes
2. **NUNCA** quebrar retrocompatibilidade
3. **NUNCA** executar deploy automático
4. **NUNCA** alterar Git sem autorização
5. **NUNCA** committar sem testes passando
6. **NUNCA** pular etapas do MétodoDev

### Segurança
1. **NUNCA** expor credenciais
2. **NUNCA** committar .env
3. **SEMPRE** usar variáveis de ambiente
4. **VALIDAR** todas as entradas
5. **CRIAR** backup antes de migrações

### Protocolo Obrigatório
ANTES de qualquer alteração estrutural:
1. BACKUP
2. PLANO
3. APROVAÇÃO
4. EXECUÇÃO
5. VALIDAÇÃO

---

## Arquitetura Alvo

### Estrutura Proposta
```
EraserID/
├── src/
│   ├── core/              # Interfaces e lógica de negócio pura
│   │   ├── interfaces/    # Protocol/ABC para cada módulo
│   │   ├── models/        # Dataclasses/NamedTuples
│   │   └── pipeline/      # Configuração do pipeline
│   ├── adapters/          # Implementações concretas
│   │   ├── converters/    # PyMuPDF, markitdown
│   │   ├── anonymizer/    # Regex patterns
│   │   ├── exporters/     # YAML, Markdown
│   │   └── ocr/           # Futuro: engines OCR
│   ├── services/          # Serviços externos (futuro)
│   └── config/            # Configuração centralizada
├── ui/                    # Interface gráfica PySide6
├── tests/                 # Testes
├── docs/                  # Documentação
└── packaging/             # Empacotamento
```

### Princípios
1. Núcleo (`core/`) não depende de nenhuma biblioteca externa
2. Adapters implementam interfaces definidas em core
3. UI depende de core via interfaces
4. Pipeline é configurável e composável
5. Novas funcionalidades são novos adapters, não modificações do núcleo

---

## Stack Tecnológica

| Componente | Tecnologia |
|------------|------------|
| Backend | Python 3.10+ |
| UI | PySide6 (Qt 6) |
| PDF | PyMuPDF (fitz) |
| Conversão | markitdown |
| YAML | PyYAML |
| Testes | pytest |
| Lint | ruff |
| Build | PyInstaller |

---

## Comandos Importantes

```bash
# Instalar dependências
pip install -r requirements.txt

# Rodar aplicação
./run.sh

# Rodar testes
pytest

# Rodar testes com cobertura
pytest --cov=src --cov-report=term-missing

# Rodar lint
ruff check .

# Rodar lint com correção
ruff check --fix .

# Rodar formatação
ruff format .
```

---

## Fluxo de Trabalho

### 1. Iniciar Tarefa
1. Ler esta documentação
2. Entender contexto atual
3. Perguntar se houver dúvida
4. Seguir prompts na ordem (000 → 090)

### 2. Desenvolver
1. Seguir padrões do projeto (TDD)
2. Escrever teste antes do código
3. Documentar decisões em DECISIONS.md
4. Comunicar progresso

### 3. Completar
1. Rodar testes (pytest)
2. Rodar lint (ruff)
3. Atualizar documentação
4. Registrar lições em PROJECT_MEMORY.md

---

## Checklist da IA

### Antes de Commitar
- [ ] Código segue padrões
- [ ] Testes passando
- [ ] Lint sem erros
- [ ] Sem secrets expostos
- [ ] Documentação atualizada

### Antes de Merge
- [ ] Review feito
- [ ] Testes adicionados
- [ ] CHANGELOG atualizado
- [ ] Decisões documentadas

---

## Contato

- **Responsável:** VanglDev
- **Repositório:** https://github.com/vangldev/EraserID

---

**Última atualização:** 2026-07-07
