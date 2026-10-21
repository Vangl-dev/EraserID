# Diagnóstico — Markdown de Baixa Qualidade e Anonimização Não Exportada

**Data:** 2026-07-09
**Responsável:** Vanessa GLdev
**Status:** Causas raiz identificadas

---

## Problema 1: Markdown Anonimizado Não Exportado

### Causa Raiz

O `MarkdownExporter` apenas salva `document.content` (conteúdo original), mas não salva o conteúdo anonimizado.

**Fluxo atual:**
1. Pipeline processa o documento
2. `MarkdownExporter.export()` é chamado
3. Salva apenas `document.content`
4. Conteúdo anonimizado é perdido

**Problema:** Não existe exportador para "anonymized" no registry.

### Solução

Atualizar `MarkdownExporter` para salvar ambos:
- `{nome}.md` (original)
- `{nome}_anon.md` (anonimizado)

---

## Problema 2: Qualidade da Extração

### Análise dos Métodos PyMuPDF

| Método | Resultado | Qualidade |
|--------|-----------|-----------|
| `get_text("text")` | Texto puro | ⭐⭐⭐ |
| `get_text("blocks")` | Blocos separados | ⭐⭐⭐⭐ |
| `get_text("dict")` | Estrutura completa | ⭐⭐⭐⭐ |
| `get_text("words")` | Palavras isoladas | ⭐⭐ |

### Problemas Identificados

1. **Sem formatação Markdown:**
   - Títulos não detectados
   - Listas não preservadas
   - Parágrafos misturados

2. **Estrutura perdida:**
   - Informações judiciais misturadas
   - Dados pessoais sem separação
   - Processo sem destaque

3. **Limitação do mecanismo:**
   - PyMuPDF extrai texto puro
   - Não preserva formatação visual
   - Documentos JUCESP têm layout complexo

---

## ETAPA 4: Explicação Técnica

### Por que o Markdown é desorganizado?

O PyMuPDF extrai apenas o **texto puro** do PDF, sem preservar:

1. **Estrutura visual:**
   - Títulos vs corpo de texto
   - Margens e recuos
   - Colunas

2. **Formatação:**
   - Negrito, itálico
   - Tamanhos de fonte
   - Cores

3. **Layout:**
   - Cabeçalhos
   - Rodapés
   - Números de página

### Limitação Inerente

O problema **NÃO é do EraserID**. É uma limitação do mecanismo de extração de texto de PDFs:

- PDFs são formatos visuais, não estruturados
- A extração de texto é uma "aproximação"
- Documentos judiciais têm layouts complexos
- Sem OCR ou parser avançado, a qualidade é limitada

---

## ETAPA 5: Resposta

### O problema é do EraserID ou da limitação do mecanismo?

**RESPOSTA: É uma combinação de ambos.**

**Problemas do EraserID (corrigíveis):**
1. Exportador de anonimizado não existe
2. Não há pós-processamento para melhorar formatação
3. Não há detecção de títulos automáticas

**Limitações do mecanismo (difíceis de resolver):**
1. PDFs não preservam estrutura semântica
2. Layouts complexos são difíceis de reconstruir
3. Seria necessário parser avançado ou IA

---

## Soluções Propostas

### Imediatas (Sprint atual)

1. **Corrigir exportação de anonimizado:**
   - Atualizar `MarkdownExporter`
   - Salvar `{nome}_anon.md`

2. **Melhorar extração:**
   - Usar `get_text("blocks")` em vez de `get_text()`
   - Detectar títulos por tamanho de fonte

### Futuras (Versão 1.1+)

1. **Parser avançado:**
   - Usar `get_text("dict")` para estrutura
   - Detectar títulos automaticamente
   - Preservar listas

2. **Pós-processamento:**
   - Converter para Markdown válido
   - Adicionar formatação básica

---

**Última atualização:** 2026-07-09
