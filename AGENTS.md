# EraserID — instruções para desenvolvimento

Aplicativo desktop (Python 3.12+, PySide6) que converte processos jurídicos em
Markdown sem dados pessoais, para análise por IA. Projeto em português: código,
mensagens e documentação seguem o idioma existente.

## Regra de ouro

**Nenhum dado pessoal sai do computador.**
- O MinerU (nuvem) é a única IA do fluxo e só recebe o PDF já tarjado
  localmente. Não adicione outro serviço externo nem outro modelo de IA.
- A detecção de dados pessoais é feita por regras (regex e contexto jurídico).
  O OCR local (Tesseract) só lê páginas digitalizadas para localizar os dados.
- Nenhum envio sem revisão humana aprovada (DECISION-017): todo caminho novo que
  chame o MinerU precisa passar um `review_callback`.
  Única exceção: "Só converter" (DECISION-020), PDF que o usuário confirmou não
  ter dados pessoais; vai sem tarja, só depois da confirmação explícita.
- Nunca envie, registre em log ou grave em relatório um dado pessoal em claro.
  Mensagens e logs informam só o tipo e a quantidade (ex.: "2 CPF").
- Nunca abra ou use em testes os arquivos de `output/`, `reports/` ou qualquer
  documento real. Testes usam apenas dados fictícios.

## Caminho oficial

```
PDF → redact.py (tarja local + conferência) → review.py (revisão humana) → MinerU → normalize.py
    → anonymize.py (2ª passada) → validate.py → documento.md / _anon.md
      (+ _validation.json com diagnósticos, + _mapa.yml com YAML)
```

| Arquivo | Papel |
|---------|-------|
| `src/document_pipeline/redact.py` | Tarja o PDF, limpa metadados e confere; bloqueia o envio se sobrar dado |
| `src/engines/mineru_engine.py` | `MinerUEngine` tarja, exige revisão aprovada e chama o `MinerUClient` (HTTP); único ponto de envio |
| `src/document_pipeline/redact_docx.py` | Tarja direto no DOCX (opção "MinerU também para DOCX/ODT"); conferência do pacote |
| `src/document_pipeline/ocr.py` | OCR local (Tesseract direto, psm 3 + psm 11) das páginas digitalizadas |
| `src/document_pipeline/review.py` | Pedido e decisão da revisão; possíveis nomes não confirmados |
| `src/document_pipeline/restore.py`, `ui/restore_dialog.py` | Restauração dos dados reais na resposta da IA, a partir do `_mapa.yml` |
| `ui/review_dialog.py` | Tela de revisão e `ReviewBridge` (abre a tela a partir da thread de processamento) |
| `src/document_pipeline/anonymize.py` | Detecção por regras; placeholders com papel (`ROLE_BY_LABEL`); `mapping` original → placeholder |
| `src/document_pipeline/first_names.py` | Prenomes e contextos que não são pessoa (lei, rua, instituição) |
| `src/document_pipeline/normalize.py`, `validate.py` | Normalização do Markdown e validação final |
| `src/services/pipeline_engine.py` | `_run_official_pipeline` orquestra as etapas |
| `ui/main_window.py`, `ui/progress_window.py`, `cli.py` | Entradas: janela, menu do Dolphin, linha de comando |

Formatos que não são PDF caem no caminho local (`src/connectors/local`, via
`CapabilityResolver`), sem envio externo: DOCX/TXT/HTML pelo MarkItDown;
ODT/DOC/DOTX/RTF pelo LibreOffice em segundo plano (cópia DOCX temporária, perfil
temporário, nada fica gravado), depois MarkItDown. Com `mineru_documents` ligado,
esses formatos vão ao MinerU: tarja no DOCX (`redact_docx.py`) e revisão.

## Testes e não regressão

```bash
.venv/bin/python -m pytest -q tests/unit tests/integration tests/regression
```

- Todo bug tem um ID em [docs/BUGS.md](docs/BUGS.md).
- Bug aberto: teste em `tests/regression/` com o ID no nome e `xfail(strict=True)`.
- Ao corrigir um bug: remova o `xfail`, atualize o status em `docs/BUGS.md` e o
  `CHANGELOG.md`.
- Mudança na tarja ou no envio exige teste que prove que o dado não sai
  (ver `tests/unit/test_redact.py`).

## Documentação

- `docs/ROADMAP.md`: próximas etapas e decisões pendentes.
- `docs/DECISIONS.md`: decisões de arquitetura; registre as novas ali.
- `docs/LIMITACOES.md`: limites conhecidos.
- `SECURITY.md`: regras de segurança.
- `docs/historico/`: documentos de fases anteriores, só para consulta. Podem
  estar desatualizados.

## Ambiente

- Execução: `./run.sh`, ou `./run-dev.sh` (Ubuntu via distrobox).
- Chave da API em `.env` (`MINERU_API_KEY`); nunca no código nem no git.
