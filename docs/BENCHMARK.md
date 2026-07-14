# Benchmark de Conversão — PDFs Jurídicos

**Data:** 2026-07-14 14:07
**Engines testados:** 3

## Resumo

| Engine | Documentos | Sucesso | Tempo Médio | Caracteres | Palavras |
|--------|------------|---------|-------------|------------|----------|
| PyMuPDF | 5 | 5/5 | 0.032s | 6,380 | 955 |
| MarkItDown | 5 | 0/5 | 0.000s | 0 | 0 |
| Docling | 5 | 5/5 | 9.379s | 6,599 | 967 |

## Métricas Jurídicas

| Engine | Processos | CPFs | CNPJs | Artigos | Datas | Valores |
|--------|-----------|------|-------|---------|-------|---------|
| PyMuPDF | 3 | 5 | 7 | 2 | 15 | 9 |
| MarkItDown | 0 | 0 | 0 | 0 | 0 | 0 |
| Docling | 3 | 5 | 7 | 2 | 15 | 9 |

## Detalhes por Engine

### PyMuPDF

| Documento | Categoria | Tempo | Caracteres | Palavras | Processos | CPFs | CNPJs |
|-----------|-----------|-------|------------|----------| ----------|------|-------|
| jucesp_simples.pdf | jucesp | 0.140s | 826 | 123 | 0 | 3 | 1 |
| acordao_simples.pdf | tj | 0.008s | 1,549 | 235 | 1 | 1 | 1 |
| contrato_consultoria.pdf | contratos | 0.004s | 1,595 | 240 | 0 | 0 | 2 |
| peticao_simples.pdf | peticoes | 0.005s | 1,449 | 222 | 1 | 0 | 2 |
| matricula_simples.pdf | matriculas | 0.003s | 961 | 135 | 1 | 1 | 1 |

### MarkItDown

| Documento | Categoria | Tempo | Caracteres | Palavras | Processos | CPFs | CNPJs |
|-----------|-----------|-------|------------|----------| ----------|------|-------|
| jucesp_simples.pdf | jucesp | ERRO | - | - | - | - | - |
| acordao_simples.pdf | tj | ERRO | - | - | - | - | - |
| contrato_consultoria.pdf | contratos | ERRO | - | - | - | - | - |
| peticao_simples.pdf | peticoes | ERRO | - | - | - | - | - |
| matricula_simples.pdf | matriculas | ERRO | - | - | - | - | - |

### Docling

| Documento | Categoria | Tempo | Caracteres | Palavras | Processos | CPFs | CNPJs |
|-----------|-----------|-------|------------|----------| ----------|------|-------|
| jucesp_simples.pdf | jucesp | 15.881s | 863 | 123 | 0 | 3 | 1 |
| acordao_simples.pdf | tj | 7.709s | 1,598 | 238 | 1 | 1 | 1 |
| contrato_consultoria.pdf | contratos | 8.022s | 1,656 | 240 | 0 | 0 | 2 |
| peticao_simples.pdf | peticoes | 7.775s | 1,466 | 226 | 1 | 0 | 2 |
| matricula_simples.pdf | matriculas | 7.506s | 1,016 | 140 | 1 | 1 | 1 |

## Comparação

### Velocidade

| Engine | Tempo Médio | Documentos/s |
|--------|-------------|--------------|
| MarkItDown | 0.000s | 0.00 |
| PyMuPDF | 0.032s | 156.93 |
| Docling | 9.379s | 0.53 |

### Extração de Texto

| Engine | Total Caracteres | Total Palavras | Densidade Média |
|--------|------------------|----------------|-----------------|
| Docling | 6,599 | 967 | 126.0 |
| PyMuPDF | 6,380 | 955 | 40.7 |
| MarkItDown | 0 | 0 | 0.0 |

### Detecção de Entidades Jurídicas

| Engine | Processos | CPFs | CNPJs | Artigos | Datas | Valores |
|--------|-----------|------|-------|---------|-------|---------|
| PyMuPDF | 3 | 5 | 7 | 2 | 15 | 9 |
| Docling | 3 | 5 | 7 | 2 | 15 | 9 |
| MarkItDown | 0 | 0 | 0 | 0 | 0 | 0 |

## Conclusão

### Melhores Resultados

- **Mais rápido:** PyMuPDF (0.032s)
- **Mais caracteres:** Docling (6,599)
- **Mais entidades jurídicas:** PyMuPDF
