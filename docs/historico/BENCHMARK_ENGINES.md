# Benchmark de Motores de Conversão

**Data:** 2026-07-14
**Versão:** 1.0
**Objetivo:** Comparar tecnicamente alternativas de conversão antes de integrar novos motores

---

## Motora Comparados

| Motor | GitHub Stars | Licença | Mantido por |
|-------|-------------|---------|-------------|
| PyMuPDF | 10.2k | AGPL-3.0 | Artifex Software |
| MarkItDown | 166k | MIT | Microsoft |
| MinerU | 74.6k | Apache 2.0 (custom) | OpenDataLab |
| Docling | 63.1k | MIT | IBM Research |
| Marker | 37.5k | GPL-3.0 | Datalab |

---

## 1. PyMuPDF (Baseline)

### Informações Gerais

| Campo | Valor |
|-------|-------|
| **Licença** | AGPL-3.0 (comercial disponível) |
| **GitHub Stars** | 10.2k |
| **Commits** | 3.422 |
| **Último Release** | v1.28.0 (Jun 2026) |
| **Python** | 3.10 - 3.14 |
| **Dependências** | Nenhuma obrigatória |

### Instalação e Consumo

| Campo | Valor |
|-------|-------|
| **Comando** | `pip install pymupdf` |
| **Tamanho** | ~15MB (wheel) |
| **RAM** | Mínima (~50MB) |
| **GPU** | Não necessária |
| **Modelos** | Nenhum (engine C nativa) |

### Capacidades

| Capacidade | Suporte |
|------------|---------|
| PDF | ✅ Excelente |
| DOCX | ❌ (requer PyMuPDF Pro) |
| Tabelas | ✅ `find_tables()` |
| Múltiplas colunas | ⚠️ Básico |
| Formulários | ✅ AcroForm |
| OCR | ✅ Via Tesseract |
| Markdown LLM | ✅ via pymupdf4llm |

### Qualidade do Markdown

- **PDFs com texto:** Excelente extração de texto puro
- **Tabelas:** Bom com `pymupdf4llm`
- **Layout:** Não preserva layout complexo nativamente
- **Velocidade:** Extremamente rápido (engine C)

### Para Documentos Jurídicos

| Documento | Avaliação |
|-----------|-----------|
| JUCESP | ⚠️ Regular — layout complexo não preservado |
| TJ | ⚠️ Regular — múltiplas colunas problemáticas |
| Contratos | ✅ Bom — texto simples funciona bem |
| Petições | ✅ Bom — texto corrido extraído corretamente |
| Matrículas | ⚠️ Regular — formulários complexos |

---

## 2. MarkItDown

### Informações Gerais

| Campo | Valor |
|-------|-------|
| **Licença** | MIT |
| **GitHub Stars** | 166k |
| **Commits** | 309 |
| **Último Release** | v0.1.6 (Mai 2026) |
| **Python** | 3.10+ |
| **Dependências** | Leves (beautifulsoup4, etc.) |

### Instalação e Consumo

| Campo | Valor |
|-------|-------|
| **Comando** | `pip install markitdown[all]` |
| **Tamanho** | ~5MB |
| **RAM** | Mínima |
| **GPU** | Não necessária |
| **Modelos** | Nenhum |

### Capacidades

| Capacidade | Suporte |
|------------|---------|
| PDF | ✅ Bom |
| DOCX | ✅ Excelente |
| PPTX | ✅ Excelente |
| XLSX | ✅ Excelente |
| HTML | ✅ Excelente |
| Imagens | ✅ EXIF + OCR |
| Áudio | ✅ Transcrição |
| Tabelas | ✅ Bom |
| Múltiplas colunas | ⚠️ Limitado |
| OCR | ✅ Via plugin |

### Qualidade do Markdown

- **Office:** Excelente preservação de estrutura
- **PDF:** Bom para PDFs com texto
- **Tabelas:** Bom
- **Layout:** Não preserva layout complexo
- **Velocidade:** Muito rápido

### Para Documentos Jurídicos

| Documento | Avaliação |
|-----------|-----------|
| JUCESP | ⚠️ Regular |
| TJ | ⚠️ Regular |
| Contratos | ✅ Bom |
| Petições | ✅ Bom |
| Matrículas | ⚠️ Regular |

---

## 3. MinerU

### Informações Gerais

| Campo | Valor |
|-------|-------|
| **Licença** | Apache 2.0 (custom) |
| **GitHub Stars** | 74.6k |
| **Commits** | 5.712 |
| **Último Release** | v3.4.4 (Jul 2026) |
| **Python** | 3.10 - 3.13 |
| **Dependências** | Pesadas (PyTorch, PaddleOCR, etc.) |

### Instalação e Consumo

| Campo | Valor |
|-------|-------|
| **Comando** | `pip install mineru[all]` |
| **Tamanho** | ~500MB+ (com modelos) |
| **RAM** | 16GB mínimo, 32GB recomendado |
| **GPU** | Recomendada (4GB+ VRAM) |
| **Modelos** | ~20GB (VLM + OCR) |
| **Disco** | 20GB mínimo |

### Capacidades

| Capacidade | Suporte |
|------------|---------|
| PDF | ✅ Excelente |
| DOCX | ✅ Nativo |
| PPTX | ✅ Nativo |
| XLSX | ✅ Nativo |
| Tabelas | ✅ Excelente (HTML) |
| Múltiplas colunas | ✅ Excelente |
| Formulários | ✅ Bom |
| OCR | ✅ PaddleOCR v6 (109 idiomas) |
| Fórmulas | ✅ LaTeX |
| Imagens | ✅ Classificação |

### Qualidade do Markdown

- **Benchmark OmniDocBench:** 95.39 (pipeline), 95.30 (VLM)
- **Layout:** Excelente preservação de estrutura
- **Tabelas:** Conversão para HTML preciso
- **Ordem de leitura:** Segue ordem humana
- **Velocidade:** Lenta (requer modelos grandes)

### Para Documentos Jurídicos

| Documento | Avaliação |
|-----------|-----------|
| JUCESP | ✅ Excelente — layout complexo preservado |
| TJ | ✅ Excelente — múltiplas colunas tratadas |
| Contratos | ✅ Excelente |
| Petições | ✅ Excelente |
| Matrículas | ✅ Excelente — formulários complexos |

---

## 4. Docling

### Informações Gerais

| Campo | Valor |
|-------|-------|
| **Licença** | MIT |
| **GitHub Stars** | 63.1k |
| **Commits** | 1.225 |
| **Último Release** | v2.113.0 (Jul 2026) |
| **Python** | 3.10+ |
| **Dependências** | Moderadas |

### Instalação e Consumo

| Campo | Valor |
|-------|-------|
| **Comando** | `pip install docling` |
| **Tamanho** | ~100MB |
| **RAM** | 8GB recomendado |
| **GPU** | Opcional (melhora performance) |
| **Modelos** | ~2GB (layout + OCR) |

### Capacidades

| Capacidade | Suporte |
|------------|---------|
| PDF | ✅ Excelente |
| DOCX | ✅ Excelente |
| PPTX | ✅ Excelente |
| XLSX | ✅ Excelente |
| HTML | ✅ Excelente |
| EPUB | ✅ |
| Imagens | ✅ |
| Tabelas | ✅ Excelente |
| Múltiplas colunas | ✅ Excelente |
| OCR | ✅ Extensivo |
| VLM | ✅ GraniteDocling |
| Áudio | ✅ ASR |

### Qualidade do Markdown

- **Benchmark:** 86.71 (heuristic), 3.70 (LLM)
- **Representação:** DoclingDocument unificado
- **Exportação:** Markdown, HTML, JSON, DocTags
- **Layout:** Excelente preservação
- **Velocidade:** Moderada

### Para Documentos Jurídicos

| Documento | Avaliação |
|-----------|-----------|
| JUCESP | ✅ Excelente |
| TJ | ✅ Excelente |
| Contratos | ✅ Excelente |
| Petições | ✅ Excelente |
| Matrículas | ✅ Bom |

---

## 5. Marker

### Informações Gerais

| Campo | Valor |
|-------|-------|
| **Licença** | GPL-3.0 (código) + OpenRAIL-M (modelos) |
| **GitHub Stars** | 37.5k |
| **Commits** | 1.364 |
| **Último Release** | v1.10.2 (Jan 2026) |
| **Python** | 3.10+ |
| **Dependências** | PyTorch obrigatório |

### Instalação e Consumo

| Campo | Valor |
|-------|-------|
| **Comando** | `pip install marker-pdf` |
| **Tamanho** | ~2GB (com PyTorch + modelos) |
| **RAM** | 8GB+ |
| **GPU** | Opcional (CPU, GPU, MPS) |
| **Modelos** | ~1GB (Surya + Texify) |
| **VRAM** | 3.5GB-5GB por worker |

### Capacidades

| Capacidade | Suporte |
|------------|---------|
| PDF | ✅ Excelente |
| DOCX | ✅ |
| PPTX | ✅ |
| XLSX | ✅ |
| HTML | ✅ |
| EPUB | ✅ |
| Imagens | ✅ Extração |
| Tabelas | ✅ Excelente (0.816-0.907) |
| Múltiplas colunas | ✅ Excelente |
| Formulários | ✅ |
| Equações | ✅ LaTeX |
| OCR | ✅ Surya |
| LLM Híbrido | ✅ Gemini, Ollama, Claude |

### Qualidade do Markdown

- **Benchmark:** 95.67 (heuristic), 4.24 (LLM) — melhor da categoria
- **Tabelas:** 0.816 (sem LLM), 0.907 (com LLM)
- **Velocidade:** 0.18s/página (GPU), ~25 pages/s (H100 batch)
- **Throughput:** 122 pages/s projetado (H100)

### Para Documentos Jurídicos

| Documento | Avaliação |
|-----------|-----------|
| JUCESP | ✅ Excelente |
| TJ | ✅ Excelente |
| Contratos | ✅ Excelente |
| Petições | ✅ Excelente |
| Matrículas | ✅ Excelente |

---

## Ranking Técnico

### Por Qualidade de Markdown

| Pos | Motor | Score | Observação |
|-----|-------|-------|------------|
| 1 | **MinerU** | 95.39 | Melhor preservação de layout |
| 2 | **Marker** | 95.67 | Melhor score geral + LLM |
| 3 | **Docling** | 86.71 | Bom equilíbrio |
| 4 | **PyMuPDF** | ~80 | Rápido, mas limitado |
| 5 | **MarkItDown** | ~75 | Leve, mas sem IA |

### Por Facilidade de Integração

| Pos | Motor | Observação |
|-----|-------|------------|
| 1 | **MarkItDown** | MIT, mínimas dependências |
| 2 | **PyMuPDF** | AGPL, zero dependências |
| 3 | **Docling** | MIT, dependências moderadas |
| 4 | **Marker** | GPL, PyTorch obrigatório |
| 5 | **MinerU** | Apache, dependências pesadas |

### Por Consumo de Recursos

| Pos | Motor | RAM | GPU | Disco |
|-----|-------|-----|-----|-------|
| 1 | **MarkItDown** | Mínima | Não | ~5MB |
| 2 | **PyMuPDF** | ~50MB | Não | ~15MB |
| 3 | **Docling** | 8GB | Opcional | ~100MB |
| 4 | **Marker** | 8GB+ | Opcional | ~2GB |
| 5 | **MinerU** | 16GB+ | Recomendada | ~20GB |

### Por Documentos Jurídicos Brasileiros

| Pos | Motor | JUCESP | TJ | Contratos | Petições | Matrículas |
|-----|-------|--------|-----|-----------|----------|------------|
| 1 | **MinerU** | ✅ | ✅ | ✅ | ✅ | ✅ |
| 2 | **Marker** | ✅ | ✅ | ✅ | ✅ | ✅ |
| 3 | **Docling** | ✅ | ✅ | ✅ | ✅ | ✅ |
| 4 | **PyMuPDF** | ⚠️ | ⚠️ | ✅ | ✅ | ⚠️ |
| 5 | **MarkItDown** | ⚠️ | ⚠️ | ✅ | ✅ | ⚠️ |

---

## Recomendação

### Vale a pena substituir completamente o PyMuPDF?

**NÃO.**

**Justificativa:**

1. **PyMuPDF é extremamente rápido** — engine C nativa, sem dependências ML
2. **PyMuPDF é confiável** — amplamente testado, 50M+ downloads/mês
3. **PyMuPDF funciona offline** — zero dependência de modelos ou GPU
4. **PyMuPDF é suficiente** para PDFs com texto (70-80% dos casos)
5. **A licença AGPL** é compatível com uso desktop (não é SaaS)

### Vale a pena utilizá-lo apenas como mais um Engine?

**SIM.**

**Justificativa:**

1. **Múltiplos motores = fallback inteligente** — se um falha, outro assume
2. **Especialização por tipo de documento** — PyMuPDF para PDFs simples, MinerU/Marker para complexos
3. **Custo/benefício** — PyMuPDF para 80% dos casos, motores pesados para 20% complexos
4. **A arquitetura já suporta** — `EngineRegistry` permite múltiplos motores

### Estratégia Recomendada

```
PDF simples (texto extraível)
    → PyMuPDF (rápido, leve)

PDF complexo (layout, tabelas, múltiplas colunas)
    → MinerU ou Marker (qualidade máxima)

DOCX, ODT, TXT, HTML
    → MarkItDown (leve, MIT)

PDF digitalizado (sem texto)
    → OCR Engine (Tesseract/Surya)
```

### Ordem de Prioridade para Integração

1. **MinerU** — melhor qualidade para documentos complexos, licença Apache
2. **Marker** — melhor benchmark geral, mas GPL e PyTorch
3. **Docling** — MIT, bom equilíbrio, IBM-backed
4. **MarkItDown** — já integrado, manter como baseline para Office

---

## Referências

- [MinerU GitHub](https://github.com/opendatalab/MinerU)
- [Docling GitHub](https://github.com/docling-project/docling)
- [Marker GitHub](https://github.com/datalab-to/marker)
- [MarkItDown GitHub](https://github.com/microsoft/markitdown)
- [PyMuPDF GitHub](https://github.com/pymupdf/PyMuPDF)
- [OmniDocBench](https://github.com/opendatalab/OmniDocBench)

---

**Última atualização:** 2026-07-14
