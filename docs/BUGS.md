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
| **ANON-008** | Limites da detecção de nomes por regras: forma curta que aparece **antes** do nome completo recebe placeholder próprio; o sobrenome usado após tratamento ("Sra. Silva") é tarjado em todo o documento, juntando pessoas diferentes com o mesmo sobrenome; nome raro fora da lista de prenomes e sem rótulo ou qualificação escapa. A lista de prenomes é inicial e deve ser ampliada com os dados do IBGE. | nenhum | mitigado pela revisão (SEC-012): o nome que escapa aparece como suspeita |
| **OCR-2** | Limite do OCR: uma letra lida errada torna o dado irreconhecível e ele não é tarjado; manuscrito não é lido. Mitigado pela conferência por OCR e pelo aviso das páginas lidas por OCR na revisão. | nenhum | limite conhecido (revisão) |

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
| **ANON-001** | OAB não era detectada no caminho oficial (`OAB/SP 123.456` ia para o MinerU); placa, PIS/NIT/PASEP e CNH também não. Agora: OAB em todas as formas comuns; placa, PIS e CNH quando há rótulo. | `tests/regression/…::test_anon_001_*` (inclui a tarja no PDF e casos de controle: valores, "CPC-2015", "art. 133") |
| **ANON-004** | Endereço anonimizado só em parte: número com ponto de milhar vazava (`[ENDERECO_001].578`); "Rua 7 de Setembro", "Rua Dr. Arnaldo", "s/n", "km 12" e "R." escapavam. O padrão é compartilhado com a validação (`ADDRESS_PATTERN`). | `tests/regression/…::test_anon_004_*` |
| **OBS-1** | `_validation.json` gravava os dados residuais em claro. Agora só o tipo e a linha (`"cpf (linha 3)"`). O arquivo continua sendo gerado por padrão, como o README descreve. | `tests/regression/…::test_obs_1_*` |
| **OBS-3** | A validação ignorava linhas que começam com `[`; também não reconhecia OAB nem os placeholders novos. | `tests/regression/…::test_obs_3_*`, `::test_obs_1_*` |
| **OBS-4** | Falso positivo de PESSOA: os rótulos usavam `IGNORECASE` no padrão inteiro ("O autor [PESSOA_001]"). Agora só rótulo e partículas ignoram maiúsculas. | `tests/regression/…::test_obs_4_*` (falsos positivos e nomes que precisam continuar detectados) |
| **OBS-5** | Download do Markdown (Agent API) quebrava sem charset (`bytes` no `join`) e, com `text/*` sem charset, estragava os acentos (ISO-8859-1). Agora lê bytes e decodifica UTF-8. | `tests/regression/…::test_obs_5_*`; `test_hardening.py::TestP6StreamingDownload` passou a simular bytes |
| **ANON-002** | Número de processo: a v1 anonimizava, o oficial preserva. Decidido manter (DECISION-016): não é dado pessoal e processos são públicos por padrão. | `tests/regression/…::test_anon_002_*`, `::test_peticao_ficticia_*` |
| **ANON-003** | Nome sem rótulo escapava ("MARIA SILVA, brasileira…"). Agora: qualificação das partes, prenome conhecido (`first_names.py`) e propagação para todas as ocorrências, inclusive "Prenome Sobrenome" e "Sra. Sobrenome". | `tests/regression/…::test_anon_003_*` (inclui controles: "Lei Maria da Penha", "São Paulo", "Fundação Getúlio Vargas") |
| **ANON-007** | Empresa com nome de pessoa ("Camargo Distribuidora Ltda.") não era tarjada. Agora vira `[EMPRESA_n]` quando contém nome de pessoa; as demais ("Banco do Brasil S.A.") ficam. | `tests/regression/…::test_anon_007_*`, `::test_peticao_ficticia_*` |
| **PERF-1** | A detecção por prenome olhava todo o texto anterior a cada nome: 300 páginas levavam ~36 s. Agora ~3 s. | `tests/regression/…::test_perf_1_*` |
| **OBS-7** | Títulos jurídicos em maiúsculas viravam PESSOA ("EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO", "AÇÃO DE COBRANÇA"), apagando o tipo da ação e os títulos das seções. Agora uma sequência com termo de `LEGAL_CAPS_TERMS` não é nome. | `tests/regression/…::test_obs_7_*` |
| **OBS-2** | As caixas "YAML" e "Diagnósticos" eram ignoradas pelo pipeline oficial. Agora "YAML" gera `_mapa.yml` e "Diagnósticos" grava o `_validation.json` (a validação roda sempre). | `tests/regression/…::test_obs_2_*` |
| **BUG-011** | A janela procurava `{stem}.yaml`, mas o exportador grava `{stem}_mapa.yml`: o YAML nunca apareceria. | `tests/regression/…::test_bug_011_*` |
| **SEC-010** | O modo "Gerar Markdown" (CLI e Dolphin) chamava o MinerU direto e recusava DOCX. Agora usa o pipeline oficial: PDF é tarjado, os demais formatos ficam locais. | `tests/regression/…::test_sec_010_*`, `tests/unit/test_cli.py` |
| **MD-1** | Artefatos do MinerU no Markdown: blocos ` ```txt ` em parágrafos, placeholders repetidos, numeração de página e cabeçalhos/rodapés repetidos. Tabelas que continuam nas páginas seguintes não perdem linhas. | `tests/unit/test_normalize.py` |
| **BUG-012** | Todo DOCX falhava: o MarkItDown estava instalado sem o complemento `[docx]`. Ficou visível quando a etapa 1 passou o DOCX do MinerU para o caminho local. | `tests/regression/…::test_bug_012_*` |
| **BUG-013** | ODT era anunciado como suportado, mas o MarkItDown não lê ODT; DOC e DOTX terminavam em "Nenhum connector para capabilities". Agora ODT, DOC, DOTX e RTF são convertidos localmente pelo LibreOffice; sem LibreOffice, ou em formato desconhecido, a mensagem diz para salvar como PDF ou DOCX. | `tests/unit/test_libreoffice_connector.py` (inclui ODT de verdade, quando há LibreOffice), `tests/regression/…::test_bug_013_*` |
| **MD-2** | Tabela de DOCX sem cabeçalho marcado saía quebrada (`\|  \|` + separador de 3 colunas). Agora a primeira linha vira o cabeçalho. | `tests/unit/test_normalize.py::test_tabela_com_cabecalho_vazio_*`, `::test_bug_012_*` |
| **SEC-011** | Imagens (assinatura, carimbo, foto) e texto desenhado como vetor não eram tarjados. Agora a revisão aponta as páginas com imagem e permite desenhar áreas, que viram `[OCULTO_n]` com texto e imagem removidos. | `tests/unit/test_review.py::test_area_desenhada_*`, `test_review_dialog.py::test_area_desenhada_*` |
| **SEC-012** | Nenhuma revisão humana antes do envio. Agora o `MinerUEngine` recusa enviar sem uma revisão aprovada (janela, Dolphin e CLI com `--confirmar`); cancelar não envia nada; nomes marcados e áreas desenhadas refazem a tarja a partir do original. | `tests/unit/test_review.py::test_sec_012_*`, `test_review_dialog.py::test_caminho_da_janela_principal_*`, `test_cli.py::TestCLIReview` |
| **OCR-1** | PDF digitalizado: o OCR embutido do PyMuPDF pulou a tabela inteira na primeira leitura (CPFs e nomes), e a conferência barrou o envio. Também lia "@" como "Q" e grudava aspas e travessões nos nomes ("—“Matos"). Agora o Tesseract é chamado direto, em dois modos (psm 3 e psm 11), e a busca ignora esse ruído. | `tests/unit/test_redact_ocr.py` (petição digitalizada de 2 páginas, com tabela) |
| **REAL-1** | Petição real do e-SAJ bloqueada pela conferência ("3 CPF, 2 PESSOA, 2 RG"). O diagnóstico mascarado mostrou três causas: (1) 11 dígitos dentro do protocolo do rodapé ("WJMJ12345678901") e do número do processo sem pontuação viravam CPF/RG — falsos positivos; (2) páginas com timbre (imagem grande) iam só para o OCR, ignorando o texto digital exato, e os nomes do rodapé (8,5 pt) não eram tarjados; (3) número do processo com espaço do OCR não era protegido. Agora: fronteira nos números de documento, processo protegido sem pontuação e com espaços, e tarja usando texto digital + OCR. Confirmado com o documento real em 2026-10-22: diagnóstico sem vazamentos. | `tests/regression/…::test_real_1_*` (petição fictícia no formato e-SAJ) |
| **REAL-2** | Guia DARE-SP real bloqueada pela conferência ("1 CPF"). Os blocos da linha digitável têm 11 dígitos + "-D" ("98765432101-8") e eram lidos como CPF e telefone; tarjado o bloco, a conferência achava os mesmos 11 dígitos dentro do número de controle do DARE. Agora 11 dígitos seguidos de "-D" ou ".D" não são CPF nem telefone. Confirmado com o documento real em 2026-12-14: conferência sem vazamentos. | `tests/regression/…::test_real_2_*` (guia fictícia) |
| **OCR-2** | PDF digitalizado: o Tesseract leu um único "@" como "Q&Q"; o e-mail não era reconhecido, ficava sem tarja e a conferência não avisava. Agora uma sequência de até três sinais parecidos vale como um "@". | `tests/unit/test_redact_ocr.py::test_ocr_2_*` e petição digitalizada de 2 páginas |
| **MD-3** | Artefatos do MinerU num despacho real: `R\$`, numerais romanos unicode ("ⅢI"), "Exequente: :", espaços duplos, cabeçalho do tribunal como título `#`, parágrafos quebrados no meio. | `tests/unit/test_normalize.py` (MD-3) |
| **MD-4** | O MinerU leu errado placeholders de letra pequena (`[PEssoA_003]`, `[TELEFONE_02]`): a restauração do `documento.md` falhava. Agora são consertados logo após o MinerU, só para tipos que o app gera. | `tests/regression/…::test_md_4_*` |
| **ANON-009** | Trechos jurídicos em maiúsculas viravam PESSOA ("REGIME DE CONVIVÊNCIA", "REGULAMENTAÇÃO DE GUARDA"), apagando conteúdo da peça. Mais termos jurídicos e terminações que não são de nome (-MENTO, -ÊNCIA, -AÇÃO…). | `tests/regression/…::test_anon_009_*` |
| **ANON-010** | Perfil de rede social ("@usuario") não era anonimizado e ia ao MinerU. Agora vira `[PERFIL_n]`. | `tests/regression/…::test_anon_010_*` |
| **ANON-011** | Nome após parentesco ("falecimento de", avó, tia, genitora, cônjuge, herdeiro…) não era detectado sem estar na lista de prenomes. | `tests/regression/…::test_anon_011_*` |
| **BUG-014** | "Abrir Anonimizado" e "Abrir Pasta" sem efeito: o `_anon.md` não tinha sido gerado (opção desmarcada) e o botão falhava em silêncio; no Wayland, o `xdg-open` podia abrir o Dolphin atrás das janelas. Agora o botão fica desativado com dica, abre pelo `QDesktopServices` e avisa na barra de status. | `tests/unit/test_review_dialog.py::test_botoes_da_conclusao_*` |
| **PERF-2** | Petição de 11 páginas com timbre levava muitos minutos: cada página inteira passava 4 vezes pelo OCR. Agora o OCR lê só a imagem (o texto digital é tirado de uma cópia), pula imagem sem tinta e roda páginas em paralelo. | `tests/unit/test_redact.py::test_text_over_large_blank_image_skips_ocr`, `test_redact_ocr.py` |
| **BUG-015** | Instaladores do Linux: calculavam a pasta do projeto um nível acima do certo (`packaging/` em vez da raiz), gravando no Dolphin um lançador inexistente; o `install.sh` ainda copiava o `eraserid.desktop` da raiz, removido na limpeza, com caminhos fixos de um usuário. O menu do Dolphin também listava PowerPoint, Excel e imagens (recusados) e não listava ODT, RTF, DOTX e DOCM. | `tests/unit/test_servicemenu.py` (roda os instaladores numa pasta temporária) |
| **PONTA A PONTA** | Petição fictícia completa (duas colunas, tabela, metadados): nenhum dado plantado sobra e o conteúdo jurídico é preservado. | `tests/regression/…::test_peticao_ficticia_*` (gerador em `tests/fixtures/peticao_ficticia.py`) |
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
