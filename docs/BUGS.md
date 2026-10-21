# Registro de bugs e regras de não regressão

Todo bug encontrado entra aqui com um ID. Todo bug corrigido precisa de um
teste que falhe se ele voltar.

## Como usar

1. **Bug novo:** dê o próximo ID da categoria e descreva sintoma, causa e regra.
2. **Bug aberto:** crie em `tests/regression/test_bugs_registrados.py` um teste
   com o ID no nome e `@pytest.mark.xfail(strict=True)`. O teste passa enquanto o
   bug existe e **falha quando alguém corrigir**, o que obriga a atualizar este
   arquivo.
3. **Ao corrigir:** remova o `xfail`, mude o status para corrigido e cite o teste.
4. Nunca use dado pessoal real em teste: só dados fictícios.

Categorias: **SEC** (envio e proteção de dados), **ANON** (anonimização),
**OBS** (defeitos encontrados na revisão de 2026-10-20), **BUG** (interface e
exportação), **P** (auditoria de segurança em `docs/security-audit/`).

---

## Abertos

| ID | Problema | Teste (xfail) | Etapa |
|----|----------|---------------|-------|
| **ANON-001** | OAB não é detectada no caminho oficial (`OAB/SP 123.456` vai para o MinerU). Também faltam placa, NIT, PIS, CNH e IP, que a v1 detectava. | `test_anon_001_*` | 2 |
| **ANON-003** | Nome de duas palavras sem rótulo (`MARIA SILVA, brasileira…`) não é anonimizado: a regra de maiúsculas exige 3 palavras (`anonymize.py`, padrão `all_caps`). | `test_anon_003_*` | 3 |
| **ANON-004** | Endereço anonimizado só em parte (padrões limitados em `_anonymize_address`). | nenhum | 2 |
| **ANON-007** | Nome de empresa que contém nome de pessoa (`Camargo Distribuidora Ltda.`) não é tarjado. | nenhum | 3 |
| **ANON-002** | Número de processo CNJ é protegido de propósito (`PROTECTED_PATTERNS`), o que contradiz uma correção antiga da v1. **Decisão pendente:** anonimizar ou não. | nenhum | decidir |
| **OBS-1** | `{stem}_validation.json` é sempre gravado, mesmo com "Diagnósticos" desmarcado, e lista os dados residuais **em claro** (`validate.py`, `found.append`). | `test_obs_1_*` | 2 |
| **OBS-2** | As caixas "YAML" e "Diagnósticos" da interface são ignoradas pelo pipeline oficial (mesma classe de defeito do BUG-001). | nenhum | 4 |
| **OBS-3** | A validação ignora qualquer linha que comece com `[`: `[PESSOA_001], CPF 123…` passa como válido. | `test_obs_3_*` | 2 |
| **OBS-4** | Falso positivo de PESSOA: os rótulos usam `re.IGNORECASE`, então "O autor pede tutela" vira "O autor [PESSOA_001]". Na tarja, isso apaga conteúdo jurídico do PDF enviado. | `test_obs_4_*` | 2 |
| **OBS-5** | Download do Markdown (Agent API, sem chave) quebra com `TypeError` se o servidor não informar o charset: `iter_content(decode_unicode=True)` devolve `bytes`. | `test_obs_5_*` | 2 |
| **SEC-010** | Modo "Gerar Markdown" (CLI e janela do Dolphin) recusa DOCX, enquanto o modo anonimizar converte DOCX localmente. Comportamento inconsistente. | nenhum | 4 |
| **SEC-011** | Imagens pequenas (assinatura, carimbo, foto) e texto desenhado como vetor não são tarjados. | nenhum | 5 |

## Corrigidos

| ID | Problema | Teste que protege |
|----|----------|-------------------|
| **SEC-001** | O PDF original era enviado ao MinerU antes de anonimizar. | `tests/unit/test_redact.py::test_engine_uploads_only_the_redacted_copy`, `::test_engine_does_not_call_api_when_redaction_fails` |
| **SEC-002** | Envio sem conferência: se sobrasse dado, ia mesmo assim. | `test_redact.py::test_leak_blocks_sending_and_deletes_the_file`, `::test_verification_reports_leaks_by_type_only` |
| **SEC-003** | Metadados, anexos e links iam na cópia enviada. | `test_redact.py::test_removes_personal_data_and_writes_placeholders`, `tests/regression/…::test_sec_003_*` |
| **SEC-004** | O nome do arquivo enviado revelava o cliente. | `test_mineru_engine.py::test_upload_name_never_reveals_original_file_name` (Agent), `tests/regression/…::test_sec_004_*` (Standard) |
| **SEC-005** | O documento inteiro era reenviado a cada página. | `test_mineru_engine.py::test_large_pdf_has_one_marker_per_page_and_reports_outer_ranges` |
| **SEC-006** | PDF digitalizado e formatos não PDF eram enviados. | `test_redact.py::test_scanned_page_is_refused`, `::test_large_image_is_refused_even_with_text_layer`, `::test_non_pdf_is_refused`; `test_mineru_engine.py::test_engine_accepts_only_pdf_because_only_pdf_can_be_redacted` |
| **SEC-007** | Nome quebrado por texto justificado e e-mail/número partido no fim da linha escapavam da tarja. | `test_redact.py::test_name_broken_across_lines_gets_a_single_placeholder`, `tests/regression/…::test_sec_007_*` |
| **SEC-008** | O PUT do upload herdava `Content-Type: application/json` da Session (HTTP 403). | `test_mineru_engine.py::test_upload_put_*` (7 testes) |
| **SEC-009** | `documento.md` saía com placeholders; a segunda anonimização reiniciava a numeração. | `test_redact.py::test_official_pipeline_restores_original_and_keeps_anonymized`, `::test_second_pass_continues_numbering_from_redaction`, `::test_restore_placeholders_brings_back_original_data` |
| **BUG-001** | Configuração de exportação incompatível: "Concluído" com pasta vazia. | `tests/integration/test_export_config.py::TestExportConfiguration::test_invalid_config_raises_error` |
| **BUG-002** | `_anon.md` não era gerado quando não havia dado a anonimizar. | `tests/unit/test_official_pipeline.py::test_official_pipeline_exports_original_anonymized_and_validation`, `test_export_config.py::test_anonymized_created_without_entities` |
| **BUG-006** | "Sucesso" falso com Markdown vazio ou curto (caminho local). | `tests/unit/test_document_validator.py::test_empty_document`, `::test_short_content` |

### Corrigidos sem teste (lacunas)

| ID | Problema | Regra a testar |
|----|----------|----------------|
| **BUG-003** | `AttributeError: queue_widget`/`details_widget` travava o app em qualquer arquivo. | Teste de fumaça: abrir `MainWindow` com `QT_QPA_PLATFORM=offscreen`, simular a seleção e a conclusão de um arquivo, sem exceção. |
| **BUG-004** | Faltava o import de `QTableWidgetItem`. | Importar todos os módulos de `ui/` sem erro. |
| **BUG-005** | Botões "Copiar" apontavam para o PDF original. | `ui/workers.py::_to_dict` só devolve `.md`/`_anon.md` existentes, nunca o arquivo de origem. |
| **SEC-009b** | Restauração do `documento.md` na CLI e na janela do Dolphin. | Modo markdown grava o arquivo com os dados restaurados. |

Não há nenhum teste de interface: o BUG-003 mostrou que uma refatoração de UX
sem teste de integração quebra o app (`docs/historico/DOGFOODING_RC2.md`).

## Auditoria de segurança (`docs/security-audit/triagem-achados.md`)

- **Corrigidos, com testes em `tests/unit/test_hardening.py`:**
  - **P1** ZIP bomb
  - **P5** URL sem HTTPS
  - **P6** download sem streaming (o teste simula texto; ver OBS-5)
  - **P7** HTTP 429 sem nova tentativa
  - **P10** `pdfinfo` sem `--`
- **Abertos, de nível informativo (aceitos na triagem):**
  - **P2** `sanitize_filename` morto
  - **P4** Zip Slip latente
  - **P8** sem limite de tamanho no upload
  - **P11** a chave não é mascarada em `repr`
  - **P13** `curl | bash` no `.devcontainer`
  - **P14** `xdg-open`
  - **P15** exceção bruta exibida ao usuário
  - **P17** ZIP decidido pela extensão
  - **P18** `msg` da API sem sanitizar
  - **P19** sem checagem de magic bytes
  - **P20** Session nunca fechada
  - **P21** polling sem cancelamento
  - **P22** `page_range` sem validação
- **Falsos positivos:** P3, P9, P16, P23.

## Não se aplicam mais

Bugs do caminho local antigo, do benchmark ou da v1, fora do caminho oficial:

- **BUG-007** `SpacyConnector` não registrado
- **BUG-008** PyMuPDF sem formatação Markdown
- **BUG-009** `compare_engines.py` sem `sys.path`
- **BUG-010** MarkItDown com erro nos PDFs do benchmark
- **ANON-005** filtros do spaCy e falsos positivos "RG n."/"CNPJ"
- **ANON-006** cobertura de NER binária
- **OBS-6** diagnósticos sobrescritos em lote

Se o caminho local voltar a ser usado, reabra o item correspondente.
