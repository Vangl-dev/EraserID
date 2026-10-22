# Roadmap

Objetivo: entregar o processo em Markdown, sem dados pessoais, para análise
por IA. O MinerU é a única IA do fluxo e recebe apenas o PDF tarjado
(DECISION-015). A detecção de dados é feita por regras, no computador.

| Etapa | Entrega | Bugs | Estimativa | Status |
|-------|---------|------|------------|--------|
| 1 | Tarja local antes do MinerU (PDF digital), bloqueio na conferência, nome aleatório, uma página por envio | SEC-001…009 | 1–2 dias | **feita** (branch `feat/tarja-antes-do-mineru`) |
| 2 | Correções do anonimizador e da validação: OAB, falsos positivos de rótulo, lista de exclusão, validação que ignora `[`, relatório sem dado em claro, download sem charset | ANON-001, ANON-004, OBS-1, OBS-3, OBS-4, OBS-5 | 2–3 dias | **feita** |
| 3 | Nomes por regras: qualificação das partes, propagação das ocorrências, lista de nomes do IBGE, empresas com nome de pessoa | ANON-003, ANON-007 | 2–4 dias | **feita** |
| 4 | Limpeza do Markdown devolvido (blocos ` ```txt `, cabeçalhos e rodapés repetidos) e coerência das opções da interface | OBS-2, SEC-010 | 1 dia | **feita** |
| 5 | Tela de revisão antes do envio: prévia das páginas, possíveis nomes não confirmados, tarja manual | SEC-011, ANON-008 | 3–5 dias | **feita** (SEC-012) |
| 6 | Placeholders com papel (`[REQUERIDO_1]`) e restauração dos nomes na resposta da IA | — | 1–2 dias | **feita** |
| 7 | PDF digitalizado: OCR local (Tesseract) só para localizar os dados | OCR-1 | 3–5 dias | **feita** |
| 8 | DOCX tarjado direto no XML, sem LibreOffice | SEC-010 | 2–3 dias | **feita** (opcional) |

## Antes de cada etapa

- Rodar `pytest tests/unit tests/integration tests/regression`.
- Ler os itens da etapa em [BUGS.md](BUGS.md); ao corrigir, tirar o `xfail` do teste.
