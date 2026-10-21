# Release Notes — v2.0.0

## EraserID v2.0.0 — Arquitetura de Múltiplos Motores

**Data:** 2026-07-14

---

## O que há de novo

### Arquitetura de Múltiplos Motores

O EraserID agora suporta múltiplos motores de conversão, permitindo escolher o mais adequado para cada tipo de documento:

- **PyMuPDF** — Motor principal para PDFs (ultrarrápido: 0.004s)
- **Docling** — Motor avançado para documentos complexos (IBM Research)
- **MarkItDown** — Motor para documentos Office (DOCX, ODT, TXT, HTML)

### Pipeline Unificada

A pipeline foi unificada para garantir que toda exportação anonimizada passe obrigatoriamente pela etapa de anonimização:

```
Documento → Engine → Regex → spaCy → Validação → Exportadores
```

### Benchmark Automatizado

Framework de benchmark permanente que compara engines automaticamente:

- Métricas gerais: tempo, caracteres, palavras, linhas
- Métricas jurídicas: processos, CPFs, CNPJs, artigos, datas, valores
- Relatório gerado automaticamente em `docs/BENCHMARK.md`

### AnonymizationState

Substituição do booleano `anonymized` por enum explícito com 4 estados:
- `NOT_REQUESTED`
- `PROCESSED_NO_CHANGES`
- `PROCESSED_WITH_CHANGES`
- `FAILED`

---

## Resultados do Benchmark

| Engine | Tempo | Caracteres | Processos | CPFs | CNPJs |
|--------|-------|------------|-----------|------|-------|
| PyMuPDF | 0.004s | 6,380 | 3 | 5 | 7 |
| Docling | 8.216s | 6,599 | 3 | 5 | 7 |

**Conclusão:** PyMuPDF é 2,054x mais rápido que Docling com detecção de entidades idêntica.

---

## Testes

- 162 testes (100% passando)
- Cobertura: 85%
- Tempo médio: ~24s

---

## Como atualizar

```bash
git pull
pip install -r requirements.txt
```

---

## Roadmap

### v2.1.0 (Planejado)

- OCR opcional (Tesseract)
- Integração com MinerU
- Perfis de anonimização
- Histórico de processamento

---

## Agradecimentos

Obrigado a todos os contribuidores e usuários do EraserID!

---

**Versão:** 2.0.0
**Licença:** MIT
**Suporte:** https://github.com/vangldev/EraserID/issues
