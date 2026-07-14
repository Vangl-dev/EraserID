# Relatório de Release — EraserID v1.0.1

**Data:** 2026-07-14
**Versão:** 1.0.1
**Status:** Release Estável — Consolidação

---

## Resumo

| Campo | Valor |
|-------|-------|
| **Versão** | 1.0.1 |
| **Data da Release** | 2026-07-14 |
| **Versão Anterior** | 1.0.0 |
| **Tipo** | Consolidação de documentação |

---

## Testes

| Métrica | Valor |
|---------|-------|
| Testes Unitários | 105 |
| Testes Integração | 5 |
| Total | 110 |
| Passando | 110/110 (100%) |
| Cobertura | 72% |

---

## Funcionalidades Concluídas (v1.0.0)

| Funcionalidade | Status |
|----------------|--------|
| Conversão PDF/DOCX/ODT/TXT/HTML → Markdown | ✅ |
| Anonimização Regex (CPF, CNPJ, RG, OAB, Email, Telefone, Processo, Placas, NIT, PIS, CNH, IP) | ✅ |
| Anonimização spaCy NER (Nomes, Empresas, Endereços) | ✅ |
| Exportação Markdown original | ✅ |
| Exportação Markdown anonimizado | ✅ |
| Exportação YAML com mapeamento | ✅ |
| Drag & Drop nativo | ✅ |
| Processamento individual ou em lote | ✅ |
| Cópia direta para área de transferência | ✅ |
| Interface desktop com tema nativo Qt/KDE | ✅ |
| Persistência de configurações (QSettings) | ✅ |
| Funcionamento 100% offline | ✅ |
| Build automático Windows (GitHub Actions) | ✅ |
| Classificação de qualidade do Markdown | ✅ |
| Métricas de conversão | ✅ |
| Mensagens de erro amigáveis | ✅ |

---

## Limitações Conhecidas

| Limitação | Severidade | Descrição |
|-----------|------------|-----------|
| PDFs baseados em imagem | Alta | Exigem OCR (Tesseract, EasyOCR) |
| PDFs com múltiplas colunas | Média | Markdown pode ficar desorganizado |
| Documentos diagramados | Média | Estrutura pode ser perdida |
| Tabelas complexas | Baixa | Células mescladas podem ser perdidas |
| Anonimização Regex + spaCy | Média | Sempre requer revisão humana |

Ver `docs/LIMITACOES.md` para detalhes completos.

---

## Pendências para v1.1.0

| Pendência | Prioridade | Sprint |
|-----------|------------|--------|
| Arquitetura de múltiplos motores | Alta | 1.1.1 |
| OCR opcional (Tesseract) | Alta | 1.1.2 |
| Classificação de qualidade avançada | Média | 1.1.3 |
| Perfis de anonimização | Média | 1.1.4 |
| Histórico de processamento | Baixa | 1.1.5 |
| Integração MinerU | Média | 1.2.0 |

Ver `docs/ROADMAP_1.1.md` para detalhes completos.

---

## Artefatos da Release

| Artefato | Localização |
|----------|-------------|
| Código fonte | `src/`, `ui/`, `main.py` |
| Testes | `tests/unit/`, `tests/integration/` |
| Documentação | `README.md`, `CHANGELOG.md`, `docs/` |
| Build Windows | `.github/workflows/build-windows.yml` |
| Empacotamento | `packaging/windows/`, `packaging/linux/` |

---

## Notas

- Esta release é de consolidação e documentação
- Nenhuma funcionalidade nova foi implementada
- Interface, pipeline e processamento permanecem inalterados
- Módulos legados (converters/, processors/, anonymizer/, exporters/) ainda existem para referência, mas não são utilizados pela arquitetura atual

---

**Última atualização:** 2026-07-14
