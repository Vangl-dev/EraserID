# Limitações Conhecidas — EraserID v1.0.0

**Data:** 2026-07-09
**Versão:** 1.0.0
**Status:** Documentação oficial

---

## Visão Geral

O EraserID é uma ferramenta de conversão e anonimização documental. Esta documentação lista as limitações conhecidas do mecanismo atual de extração de texto.

**Importante:** Estas limitações **não são bugs**. São características inerentes ao mecanismo de extração de texto de PDFs.

---

## 1. PDFs Baseados em Imagem

### Descrição

PDFs digitalizados ou fotografados não têm texto. O OCR local (Tesseract) lê
a imagem só para localizar os dados; a tarja apaga os pixels; uma segunda
leitura por OCR confere o resultado antes da revisão.

### Limites

- O OCR pode errar letras: um dado lido errado não é reconhecido e não é tarjado.
  A revisão avisa as páginas lidas por OCR; confira cada uma.
- Manuscritos, carimbos e fotos não são lidos: desenhe a área na revisão.
- Lento em máquina modesta: duas leituras para localizar e uma para conferir, por página.
- Sem Tesseract com português instalado, o PDF digitalizado é recusado.

---

## 2. PDFs com Múltiplas Colunas

### Descrição

Documentos com layout de múltiplas colunas (jornais, revistas, artigos científicos) podem gerar Markdown desorganizado.

### Exemplos

- Artigos acadêmicos
- Jornais e revistas
- Documentos com layout editorial
- Diários Oficiais

### Comportamento Esperado

- Texto extraído em ordem incorreta
- Colunas misturadas
- Parágrafos fragmentados

### Solução Necessária

- Parser de layout avançado
- Detecção de colunas
- Reconstrução da ordem de leitura

---

## 3. Documentos Extremamente Diagramados

### Descrição

Documentos com layouts complexos e muitos elementos visuais podem perder estrutura na extração.

### Exemplos

- Processos judiciais (JUCESP, TJSP, etc.)
- Contratos com tabelas complexas
- Documentos com logs e diagramas
- Formulários preenchidos

### Comportamento Esperado

- Markdown com texto desorganizado
- Informações misturadas
- Estrutura preservada parcialmente

### Solução Necessária

- Parser semântico
- Detecção automática de seções
- Preservação de hierarquia

---

## 4. Tabelas Complexas

### Descrição

Tabelas com células mescladas ou layout complexo podem ser convertidas incorretamente.

### Exemplos

- Planilhas embutidas em PDF
- Tabelas de dados financeiros
- Formulários com múltiplas colunas

### Comportamento Esperado

- Tabela convertida como texto corrido
- Células mescladas perdidas
- Dados misturados

### Solução Necessária

- Parser de tabelas
- Preservação de estrutura tabular

---

## 5. Caracteres Especiais e Codificação

### Descrição

Alguns PDFs utilizam codificações não padrão ou fontes embutidas de forma não convencional.

### Exemplos

- PDFs com fontes embutidas incompletas
- Documentos com caracteres especiais
- PDFs gerados por softwares antigos

### Comportamento Esperado

- Caracteres corrompidos
- Texto ilegível
-_encoding errors_

### Solução Necessária

- Detecção automática de codificação
- Mapeamento de fontes

---

## 6. PDFs Protegidos

### Descrição

PDFs com proteção contra cópia ou extração de texto.

### Exemplos

- eBooks protegidos
- Documentos corporativos com DRM
- PDFs com senha

### Comportamento Esperado

- Erro de acesso
- Markdown vazio

### Solução Necessária

- Remoção de proteção (quando legal)
- Aviso ao usuário

---

## 7. Anonimização Baseada em Regex + spaCy

### Descrição

A anonimização do EraserID utiliza detecção por Regex (padrões fixos) e spaCy NER (reconhecimento de entidades). Ambos os mecanismos são probabilísticos e podem gerar falsos positivos ou falsos negativos.

### Comportamento Esperado

- Falsos positivos: entidades não-sensíveis marcadas como sensíveis
- Falsos negativos: entidades sensíveis não detectadas
- Nomes pouco comuns podem não ser reconhecidos pelo spaCy
- Endereços incompletos podem não ser detectados

### Solução Necessária

- Revisão humana sempre recomendada
- Perfis de anonimização por domínio (v1.1)
- Redução de falsos positivos via exclusões configuráveis

---

## 8. Tarja Antes do Envio ao MinerU

### Descrição

O PDF é tarjado no computador antes do envio (DECISION-015). A tarja cobre
apenas os dados que o anonimizador detecta no texto do PDF.

### Exemplos

- Nome raro (fora da lista de prenomes) sem rótulo processual e fora da qualificação das partes
- Pessoas diferentes com o mesmo sobrenome usado após tratamento ("Sra. Silva") recebem o mesmo placeholder
- Assinatura manuscrita, carimbo ou foto: não são tarjados automaticamente; a revisão aponta as páginas com imagem e o usuário desenha a área
- Texto desenhado como vetor, sem camada de texto

### Comportamento Esperado

- Dado não detectado é enviado ao MinerU
- PDF com página digitalizada ou imagem grande é recusado
- Outros formatos são convertidos localmente, sem envio
- Placeholder pequeno demais para a área tarjada pode sair ilegível

### Solução Necessária

- Melhorar a detecção de nomes por regras (qualificação, propagação, lista de nomes)
- OCR local para PDFs digitalizados

---

## Resumo das Limitações

| Limitação | Severidade | Solução |
|-----------|------------|---------|
| PDFs baseados em imagem | Alta | OCR |
| Múltiplas colunas | Média | Parser avançado |
| Layouts complexos | Média | Parser semântico |
| Tabelas complexas | Baixa | Parser de tabelas |
| Caracteres especiais | Baixa | Detecção de codificação |
| PDFs protegidos | Baixa | Remoção de proteção |
| Anonimização Regex + spaCy | Média | Revisão humana sempre |

---

## Nota Técnica

**Importante:** A anonimização é uma ferramenta de apoio. Nenhum resultado de anonimização deve ser considerado definitivo sem revisão humana. O EraserID reduz o trabalho manual, mas não substitui a verificação profissional.

O PyMuPDF (utilizado pelo EraserID) extrai texto puro dos PDFs, sem preservar:

- Estrutura visual (títulos, recuos)
- Formatação (negrito, itálico)
- Layout (colunas, tabelas)

Esta é uma limitação inerente ao formato PDF, que é um formato visual, não estruturado.

Para documentos que exigem preservação completa da estrutura, seriam necessários:

- OCR + Parser avançado
- IA para reconstrução de layout
- Engines especializadas (MinerU, etc.)

---

**Última atualização:** 2026-07-14
