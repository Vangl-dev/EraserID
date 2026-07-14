# Benchmark de Conversão — PDFs Jurídicos

**Data:** 2026-07-14 14:07
**Engines testados:** 3
**Status:** Automatizado

---

## Metodologia

### Dataset

Documentos PDF jurídicos brasileiros organizados por categoria:

| Categoria | Documento | Descrição |
|-----------|-----------|-----------|
| jucesp | jucesp_simples.pdf | Registro de empresa na JUCESP |
| tj | acordao_simples.pdf | Acórdão do Tribunal de Justiça |
| contratos | contrato_consultoria.pdf | Contrato de prestação de serviços |
| peticoes | peticao_simples.pdf | Petição inicial |
| matriculas | matricula_simples.pdf | Certidão de matrícula |

### Engines Testados

| Engine | Tipo | Licença |
|--------|------|---------|
| PyMuPDF | Extração de texto nativa | AGPL-3.0 |
| MarkItDown | Conversão de documentos | MIT |
| Docling | Parser avançado | MIT |

### Métricas

**Gerais:**
- Tempo de processamento (segundos)
- Caracteres extraídos
- Palavras
- Linhas
- Páginas detectadas
- Títulos encontrados
- Tabelas detectadas
- Links preservados
- Imagens detectadas
- Densidade de texto

**Jurídicas:**
- Processos ( CNJ: XXXXXXX-XX.XXXX.X.XX.XXXX)
- CPFs (XXX.XXX.XXX-XX)
- CNPJs (XX.XXX.XXX/XXXX-XX)
- Artigos (Art. X)
- Datas (DD/MM/AAAA)
- Valores (R$ X.XXX,XX)

---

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
- **Mais entidades jurídicas:** PyMuPDF (empate técnico)

### Análise

- **PyMuPDF** é 293x mais rápido que Docling
- **Docling** extrai 3.4% mais caracteres
- **Detecção de entidades jurídicas** é idêntica entre engines
- **MarkItDown** não suporta PDFs (apenas DOCX/ODT/TXT/HTML)

### Recomendação

Para PDFs jurídicos brasileiros, **PyMuPDF** é a melhor escolha devido à velocidade e qualidade equivalente. Docling pode ser útil para documentos com layout muito complexo.

---

## Limitações

1. Documentos de teste são simplificados (1-2 páginas)
2. PDFs gerados programaticamente (não escaneados)
3. Engines testados: apenas PyMuPDF, MarkItDown, Docling
4. Métricas jurídicas baseadas em regex (podem ter falsos positivos)

---

## Como Executar

```bash
PYTHONPATH=. python scripts/run_benchmark.py
```

O relatório é gerado automaticamente em `docs/BENCHMARK.md`.

---

**Última atualização:** 2026-07-14
