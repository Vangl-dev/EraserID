# Relatório de Dogfooding — Sprint RC-2

**Data:** 2026-07-09
**Avaliador:** Vanessa GLdev (atuando como usuário final crítico)
**Versão Testada:** 1.0.0-rc2
**Objetivo:** Encontrar motivos para NÃO publicar a versão 1.0

---

## ETAPA 1: Execução do EraserID

### Método de Teste
- Execução via terminal Ubuntu (distrobox)
- Análise do código-fonte
- Verificação de widgets e componentes

### Resultado
❌ **APLICATIVO NÃO FUNCIONAL** — Erro crítico impede uso

---

## ETAPA 2: Sessão Completa de Uso

### Testes Realizados

| Cenário | Status | Observação |
|---------|--------|------------|
| PDF eletrônico | ❌ NÃO TESTADO | Aplicativo trava antes de processar |
| PDF digitalizado | ❌ NÃO TESTADO | Aplicativo trava antes de processar |
| DOCX | ❌ NÃO TESTADO | Aplicativo trava antes de processar |
| Pasta com documentos | ❌ NÃO TESTADO | Aplicativo trava antes de processar |
| Documento sem texto | ❌ NÃO TESTADO | Aplicativo trava antes de processar |
| Documento corrompido | ❌ NÃO TESTADO | Aplicativo trava antes de processar |
| Documento grande | ❌ NÃO TESTADO | Aplicativo trava antes de processar |
| Documento pequeno | ❌ NÃO TESTADO | Aplicativo trava antes de processar |

### Motivo da Falha
O aplicativo abre corretamente, mas **trava imediatamente** ao tentar processar qualquer arquivo. O erro ocorre porque:

```python
# main_window.py linha 290
self.queue_widget.limpar()  # AttributeError: 'MainWindow' has no attribute 'queue_widget'

# main_window.py linha 295
idx = self.queue_widget.adicionar(nome)  # Mesmo erro
```

**Causa raiz:** O `queue_widget` e `details_widget` são importados e utilizados no código, mas **nunca são criados** no método `_build_ui()`. Eles foram removidos do layout na Sprint 1.0.7, mas as referências no código não foram atualizadas.

---

## ETAPA 3: Situações Incomodantes

### Bugs Críticos Encontrados

#### BUG-001: AttributeError ao processar arquivos
- **Severidade:** CRÍTICA (impede uso)
- **Descrição:** `queue_widget` e `details_widget` não existem mas são referenciados
- **Impacto:** Aplicativo trava ao tentar processar qualquer arquivo
- **Reprodução:** Abrir aplicativo → Selecionar arquivo → Erro
- **Mensagem de erro:** `'MainWindow' object has no attribute 'queue_widget'`

#### BUG-002: Código morto não removido
- **Severidade:** MÉDIA
- **Descrição:** `QueueWidget` e `DetailsWidget` são importados mas não utilizados
- **Impacto:** Confusão para desenvolvedores, aumento do tamanho do código

---

## ETAPA 4: Avaliação Crítica da Interface

### Perguntas de Avaliação

**A interface ficou realmente melhor que a versão anterior?**
- **RESPOSTA:** NÃO. A interface antiga (screenshot) era mais simples e funcional. A nova interface tem widgets que não existem (`queue_widget`, `details_widget`), tornando o aplicativo não funcional.

**Existe algum painel ocupando espaço sem utilidade?**
- **RESPOSTA:** SIM. O `StatsWidget` na lateral direita ocupa espaço mas não agrega valor real para o usuário final. Um advogado não precisa ver "Arquivos processados: 0" o tempo todo.

**Existe informação demais?**
- **RESPOSTA:** SIM. A tabela de resultados é útil, mas os "Detalhes" (que não existem) seriam redundantes.

**Existe informação de menos?**
- **RESPOSTA:** NÃO. As informações essenciais estão presentes.

**Voltaria para algum elemento da interface antiga?**
- **RESPOSTA:** SIM. A interface antiga era mais limpa:
  - Menos painéis
  - Botões mais claros
  - Fluxo mais intuitivo
  - Sem widgets quebrados

---

## ETAPA 5: Avaliação da Conversão

### Não foi possível avaliar
O aplicativo trava antes de processar qualquer arquivo. A conversão não pode ser testada.

---

## ETAPA 6: Validação da Confiabilidade

### Perguntas de Confiabilidade

**O aplicativo abre sempre?**
- **RESPOSTA:** SIM. O aplicativo abre corretamente.

**Os botões sempre funcionam?**
- **RESPOSTA:** NÃO. Os botões de processamento causam `AttributeError`.

**Existe alguma situação em que o usuário possa perder tempo ou confiar em um resultado incorreto?**
- **RESPOSTA:** SIM. O usuário pode perder tempo tentando usar um aplicativo quebrado. Não há risco de resultado incorreto porque nenhum resultado é gerado.

---

## ETAPA 7: Relatório de Problemas

### Bugs Críticos (Impedem Publicação)

| ID | Descrição | Severidade | Status |
|----|-----------|------------|--------|
| BUG-001 | `queue_widget` não existe mas é referenciado | CRÍTICA | ABERTO |
| BUG-002 | `details_widget` não existe mas é referenciado | CRÍTICA | ABERTO |

### Problemas de UX (Incomodam, mas não impedem)

| ID | Descrição | Severidade | Status |
|----|-----------|------------|--------|
| UX-001 | `StatsWidget` ocupa espaço sem valor real | MÉDIA | ABERTO |
| UX-002 | Interface antiga era mais limpa e funcional | MÉDIA | ABERTO |
| UX-003 | Código morto confunde desenvolvedores | BAIXA | ABERTO |

### Melhorias Futuras (Versão 1.1)

| ID | Descrição |
|----|-----------|
| IMP-001 | Simplificar layout removendo widgets desnecessários |
| IMP-002 | Adicionar tooltips informativos |
| IMP-003 | Implementar modo escuro/claro |
| IMP-004 | Adicionar atalhos de teclado |
| IMP-005 | Implementar histórico de conversões |

---

## ETAPA 8: Resposta Final

### Pergunta 1: Você publicaria esta versão para um cliente pagante?

**RESPOSTA: NÃO**

**Justificativa:**
A versão 1.0.0-rc2 contém um bug crítico que impede o uso do aplicativo. O `queue_widget` e `details_widget` são referenciados no código mas nunca são criados, causando `AttributeError` ao tentar processar qualquer arquivo. Um cliente pagante não conseguiria usar o aplicativo para seu propósito principal (conversão de documentos).

---

### Pergunta 2: Se fosse seu programa, você utilizaria diariamente sem receio?

**RESPOSTA: NÃO**

**Justificativa:**
1. **Bug crítico:** O aplicativo não funciona para processamento de arquivos
2. **Interface confusa:** A nova interface é mais complexa que a anterior, com widgets que não existem
3. **Código morto:** Importações e referências a widgets não utilizados
4. **Falta de testes de integração:** O bug não foi detectado porque não há testes que simulam o uso real do aplicativo

---

## Conclusão

### Decisão: NÃO PUBLICAR

A versão 1.0.0-rc2 **NÃO está apta para publicação**. O bug crítico (BUG-001/BUG-002) impede que o aplicativo funcione para seu propósito principal.

### Ações Necessárias

1. **IMEDIATO:** Criar ou remover `queue_widget` e `details_widget`
2. **IMEDIATO:** Atualizar todas as referências no código
3. **CURTO PRAZO:** Remover código morto
4. **MÉDIO PRAZO:** Reavaliar necessidade do `StatsWidget`

### Lição Aprendida

A Sprint 1.0.7 (Melhoria de UX) piorou a experiência do usuário ao:
1. Adicionar novos widgets (`ResultsTableWidget`) sem remover os antigos
2. Criar dependências em widgets que não existem
3. Não executar testes de integração após mudanças na interface

**Recomendação:** Reverter para a interface anterior ou corrigir os bugs críticos antes de prosseguir.

---

**Última atualização:** 2026-07-09
