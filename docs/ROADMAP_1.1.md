# Roadmap — EraserID v1.1

**Data:** 2026-07-09
**Versão Alvo:** 1.1.0
**Status:** Planejamento

---

## Objetivo

Expandir as capacidades do EraserID com base nas limitações identificadas na v1.0.0.

**Princípio:** Todas as melhorias devem ser motivadas por documentos reais, não por hipóteses.

---

## Funcionalidades Planejadas

### 1. Arquitetura de Múltiplos Motores de Conversão

**Prioridade:** Alta

**Descrição:**
Implementar suporte a múltiplos motores de extração de texto, permitindo escolher o mais adequado para cada tipo de documento.

**Motores pretendidos:**
- PyMuPDF (atual) - PDFs com texto
- MarkItDown (atual) - DOCX, ODT, HTML
- Tesseract OCR - PDFs baseados em imagem
- MinerU - Documentos complexos (se viável)

**Benefício:**
- Melhor qualidade de extração
- Suporte a mais formatos
- Fallback automático

---

### 2. OCR Opcional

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

**Benefício:**
- Suporte a documentos digitalizados
- Redução de "falhas" na conversão

---

### 3. Integração com MinerU (Futura)

**Prioridade:** Média

**Descrição:**
Avaliar viabilidade de integração com o MinerU para documentos extremamente complexos.

**Critérios de viabilidade:**
- Funcionamento offline
- Tamanho aceitável do modelo
- Performance em CPU
- Licença compatível

**Status:**
- Estudo técnico já realizado (Sprint RC-6)
- Instalação pendente
- Validação com documentos reais pendente

---

### 4. Melhorias na Classificação de Qualidade

**Prioridade:** Média

**Descrição:**
Aprimorar a classificação da qualidade do Markdown produzido.

**Melhorias:**
- Detectar automaticamente PDFs baseados em imagem
- Identificar documentos com múltiplas colunas
- Classificar qualidade da estrutura (não apenas tamanho)
- Sugerir motor alternativo quando necessário

**Classificação atual:**
- Excelente (≥2000 chars)
- Boa (≥500 chars)
- Parcial (≥50 chars)
- Insuficiente (<50 chars)
- Falhou (0 chars)

**Classificação pretendida:**
- Adicionar: "Requer OCR"
- Adicionar: "Layout complexo"
- Adicionar: "Múltiplas colunas"

---

### 5. Perfis de Anonimização

**Prioridade:** Média

**Descrição:**
Permitir ao usuário escolher perfis de anonimização pré-configurados.

**Perfis sugeridos:**
- **Jurídico:** Foco em CPF, CNPJ, Processo, OAB, Nomes
- **Médico:** Foco em prontuários, laudos, receitas
- **Financeiro:** Foco em contas, transações, dados bancários
- **Personalizado:** Seleção manual de entidades

**Benefício:**
- Facilidade de uso
- Anonimização mais precisa
- Menos falsos positivos

---

### 6. Histórico de Processamento

**Prioridade:** Baixa

**Descrição:**
Manter registro das conversões anteriores para referência.

**Funcionalidades:**
- Lista de documentos processados
- Estatísticas de uso
- Possibilidade de reprocessar
- Exportação do histórico

**Benefício:**
- Rastreabilidade
- Análise de uso
- Reprocessamento fácil

---

## Cronograma Estimado

| Funcionalidade | Sprint | Prazo Estimado |
|----------------|--------|----------------|
| Arquitetura de múltiplos motores | 1.1.1 | 2 semanas |
| OCR Opcional | 1.1.2 | 3 semanas |
| Classificação de qualidade | 1.1.3 | 1 semana |
| Perfis de anonimização | 1.1.4 | 2 semanas |
| Histórico de processamento | 1.1.5 | 1 semana |
| Integração MinerU | 1.2.0 | 4 semanas |

---

## Princípios de Desenvolvimento

1. **Documentos reais primeiro:** Cada melhoria deve ser motivada por um caso de uso real
2. **Não quebrar funcionalidade existente:** Todas as mudanças devem ser retrocompatíveis
3. **Manter offline:** Preferência por soluções que funcionem sem internet
4. **Simplicidade:** Evitar complexidade desnecessária
5. **Testes:** Toda nova funcionalidade deve ter testes

---

## Limitações que Permanecerão

As seguintes limitações **não serão tratadas** na v1.1:

- PDFs protegidos com DRM
- Documentos com codificação exótica
- Layouts editoriais extremamente complexos
- Tabelas com células mescladas

Estas limitações requerem soluções muito complexas para o escopo do projeto.

---

**Última atualização:** 2026-07-09
