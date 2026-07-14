# Roadmap — EraserID v2.1

**Data:** 2026-07-14
**Versão Alvo:** 2.1.0
**Status:** Planejamento

---

## Objetivo

Expandir as capacidades do EraserID com base nas limitações identificadas na v2.0.0.

**Princípio:** Todas as melhorias devem ser motivadas por documentos reais, não por hipóteses.

---

## Funcionalidades Concluídas (v2.0.0)

### ✅ Arquitetura de Múltiplos Motores de Conversão

**Concluído:** Sprint 1.1.0

- Interface `ConversionEngine` implementada
- `PyMuPDFEngine` implementado
- `MarkItDownEngine` implementado
- `DoclingEngine` integrado experimentalmente
- `EngineRegistry` para gerenciar motores

### ✅ Pipeline Unificada

**Concluído:** Sprint 1.2.1

- Conversão → Regex → spaCy → Exportação
- `AnonymizationState` enum
- Exportadores simplificados

### ✅ Benchmark Automatizado

**Concluído:** Sprint 2.0.0 e 2.1.0

- Framework de benchmark com métricas jurídicas
- Comparação automática entre engines
- Relatório gerado automaticamente

---

## Funcionalidades Planejadas (v2.1.0)

### 1. OCR Opcional

**Prioridade:** Alta

**Descrição:**
Integrar motor OCR para processar PDFs baseados em imagem.

**Componentes:**
- Tesseract OCR
- Modelo de português brasileiro
- Detecção automática de necessidade de OCR

**Fluxo:**
```
PDF → PyMuPDF → Texto vazio? → Tesseract OCR → Texto extraído
```

---

### 2. Integração com MinerU

**Prioridade:** Média

**Descrição:**
Avaliar viabilidade de integração com o MinerU para documentos extremamente complexos.

**Critérios de viabilidade:**
- Funcionamento offline
- Tamanho aceitável do modelo
- Performance em CPU
- Licença compatível

---

### 3. Perfis de Anonimização

**Prioridade:** Média

**Descrição:**
Permitir ao usuário escolher perfis de anonimização pré-configurados.

**Perfis sugeridos:**
- **Jurídico:** Foco em CPF, CNPJ, Processo, OAB, Nomes
- **Médico:** Foco em prontuários, laudos, receitas
- **Financeiro:** Foco em contas, transações, dados bancários
- **Personalizado:** Seleção manual de entidades

---

### 4. Histórico de Processamento

**Prioridade:** Baixa

**Descrição:**
Manter registro das conversões anteriores para referência.

**Funcionalidades:**
- Lista de documentos processados
- Estatísticas de uso
- Possibilidade de reprocessar
- Exportação do histórico

---

## Princípios de Desenvolvimento

1. **Documentos reais primeiro:** Cada melhoria deve ser motivada por um caso de uso real
2. **Não quebrar funcionalidade existente:** Todas as mudanças devem ser retrocompatíveis
3. **Manter offline:** Preferência por soluções que funcionem sem internet
4. **Simplicidade:** Evitar complexidade desnecessária
5. **Testes:** Toda nova funcionalidade deve ter testes

---

## Limitações que Permanecerão

As seguintes limitações **não serão tratadas** na v2.1:

- PDFs protegidos com DRM
- Documentos com codificação exótica
- Layouts editoriais extremamente complexos
- Tabelas com células mescladas

Estas limitações requerem soluções muito complexas para o escopo do projeto.

---

**Última atualização:** 2026-07-14
