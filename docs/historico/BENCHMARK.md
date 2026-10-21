# Benchmark de Conversão — PDFs Jurídicos

**Data:** 2026-07-14 15:09
**Engines testados:** 3

## Resumo

| Engine | Documentos | Sucesso | Tempo Médio | Caracteres | Palavras |
|--------|------------|---------|-------------|------------|----------|
| PyMuPDF | 5 | 5/5 | 0.004s | 6,380 | 955 |
| MarkItDown | 5 | 0/5 | 0.000s | 0 | 0 |
| Docling | 5 | 5/5 | 8.216s | 6,599 | 967 |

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
| jucesp_simples.pdf | jucesp | 0.009s | 826 | 123 | 0 | 3 | 1 |
| acordao_simples.pdf | tj | 0.003s | 1,549 | 235 | 1 | 1 | 1 |
| contrato_consultoria.pdf | contratos | 0.003s | 1,595 | 240 | 0 | 0 | 2 |
| peticao_simples.pdf | peticoes | 0.003s | 1,449 | 222 | 1 | 0 | 2 |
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
| jucesp_simples.pdf | jucesp | 14.307s | 863 | 123 | 0 | 3 | 1 |
| acordao_simples.pdf | tj | 7.163s | 1,598 | 238 | 1 | 1 | 1 |
| contrato_consultoria.pdf | contratos | 6.592s | 1,656 | 240 | 0 | 0 | 2 |
| peticao_simples.pdf | peticoes | 6.312s | 1,466 | 226 | 1 | 0 | 2 |
| matricula_simples.pdf | matriculas | 6.707s | 1,016 | 140 | 1 | 1 | 1 |

## Comparação

### Velocidade

| Engine | Tempo Médio | Documentos/s |
|--------|-------------|--------------|
| MarkItDown | 0.000s | 0.00 |
| PyMuPDF | 0.004s | 1181.21 |
| Docling | 8.216s | 0.61 |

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

- **Mais rápido:** PyMuPDF (0.004s)
- **Mais caracteres:** Docling (6,599)
- **Mais entidades jurídicas:** PyMuPDF

---

## Ferramenta de Comparação

O EraserID possui uma ferramenta interna para comparar resultados
de diferentes engines em um único documento.

### Uso

```bash
# Comparar todas as engines disponíveis
python scripts/compare_engines.py documento.pdf

# Comparar engines específicas
python scripts/compare_engines.py documento.pdf --engines pymupdf,docling

# Definir diretório de saída
python scripts/compare_engines.py documento.pdf --output minha_comparacao/
```

### Saída Gerada

A ferramenta cria uma pasta com:

```
comparison/
└── nome_documento/
    ├── pymupdf.md          # Markdown gerado pelo PyMuPDF
    ├── docling.md          # Markdown gerado pelo Docling
    ├── benchmark.json      # Métricas completas em JSON
    └── REPORT.md           # Relatório comparativo em Markdown
```

### Métricas Comparadas

| Métrica | Descrição |
|---------|-----------|
| Tempo | Tempo de conversão em segundos |
| Caracteres | Total de caracteres extraídos |
| Palavras | Total de palavras |
| Processos CNJ | Números de processo detectados |
| CPFs | CPFs detectados |
| CNPJs | CNPJs detectados |
| Artigos | Referências a artigos (Art. X) |
| Datas | Datas no formato DD/MM/AAAA |
| Valores | Valores monetários (R$) |
| Títulos | Títulos Markdown (h1-h6) |
| Tabelas | Tabelas detectadas |
| Linhas | Total de linhas |

### Diferenças

Quando há dois ou mais engines bem-sucedidos, a ferramenta mostra:
- Quantidade de linhas diferentes
- Percentual de diferença
- Se os conteúdos são idênticos

### Nota

Esta ferramenta é apenas para desenvolvimento.
Não integrar à interface do EraserID.
