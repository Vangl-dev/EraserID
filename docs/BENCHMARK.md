# Benchmark de Conversão

**Data:** 2026-07-14 13:38
**Engines testados:** 2

## Resumo

| Engine | Documentos | Sucesso | Tempo Médio | Caracteres | Palavras |
|--------|------------|---------|-------------|------------|----------|
| PyMuPDF | 5 | 0/5 | 0.000s | 0 | 0 |
| MarkItDown | 5 | 5/5 | 0.020s | 6,440 | 955 |

## Detalhes por Engine

### PyMuPDF

| Documento | Categoria | Tempo | Caracteres | Palavras | Títulos | Tabelas | Links |
|-----------|-----------|-------|------------|----------| --------|---------|-------|
| jucesp_simples.txt | jucesp | ERRO | - | - | - | - | - |
| acordao_simples.txt | tj | ERRO | - | - | - | - | - |
| contrato_consultoria.txt | contratos | ERRO | - | - | - | - | - |
| peticao_simples.txt | peticoes | ERRO | - | - | - | - | - |
| matricula_simples.txt | matriculas | ERRO | - | - | - | - | - |

### MarkItDown

| Documento | Categoria | Tempo | Caracteres | Palavras | Títulos | Tabelas | Links |
|-----------|-----------|-------|------------|----------| --------|---------|-------|
| jucesp_simples.txt | jucesp | 0.029s | 833 | 123 | 0 | 0 | 0 |
| acordao_simples.txt | tj | 0.017s | 1,564 | 235 | 0 | 0 | 0 |
| contrato_consultoria.txt | contratos | 0.017s | 1,607 | 240 | 0 | 0 | 0 |
| peticao_simples.txt | peticoes | 0.018s | 1,466 | 222 | 0 | 0 | 0 |
| matricula_simples.txt | matriculas | 0.019s | 970 | 135 | 0 | 0 | 0 |

## Comparação

### Velocidade

| Engine | Tempo Médio | Documentos/s |
|--------|-------------|--------------|
| PyMuPDF | 0.000s | 0.00 |
| MarkItDown | 0.020s | 252.57 |

### Extração de Texto

| Engine | Total Caracteres | Total Palavras | Densidade Média |
|--------|------------------|----------------|-----------------|
| MarkItDown | 6,440 | 955 | 41.1 |
| PyMuPDF | 0 | 0 | 0.0 |
