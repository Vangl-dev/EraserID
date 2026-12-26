# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## Marcos Importantes

| Versão | Data | Marco |
|--------|------|-------|
| 1.0.0-rc1 | 2025-07-01 | Primeira Release Candidate |
| 1.0.0 | 2026-07-09 | Release Estável |
| 2.0.0 | 2026-07-14 | Arquitetura de Múltiplos Motores |
| 3.0.0 | 2026-07-15 | Core Estabilizado — Pós-Validação |
| 3.1.0 | 2026-07-20 | Auditoria de Conversão |
| 3.2.0 | 2026-07-20 | Correção Guiada por Evidências |
| 3.3.0 | 2026-07-20 | UX e Limpeza da Saída |

---

## [Não lançado]

### Segurança

- O PDF é tarjado localmente antes do envio ao MinerU; antes, o arquivo original era enviado (DECISION-015)
- Conferência do PDF tarjado bloqueia o envio se restar algum dado detectado
- Metadados, anexos, links e scripts são removidos da cópia enviada
- **OCR-2** e-mail em página digitalizada escapava da tarja quando o OCR lia "@" como "Q&Q"
- O nome do arquivo enviado é aleatório
- Cada página é enviada uma única vez (antes, o documento inteiro era reenviado a cada página)
- PDFs digitalizados são recusados; DOCX/ODT/TXT/HTML passam a ser convertidos localmente

- Opção "Só converter" para PDF sem dados pessoais (livros, manuais): vai ao MinerU sem tarja, só depois de confirmação, e gera só o Markdown. A janela de progresso a oferece quando a conferência bloqueia o envio; no CLI, `--so-converter --confirmar` (DECISION-020)

### Velocidade

- As páginas vão ao MinerU até 10 de cada vez, em vez de uma por uma; o Markdown continua na ordem das páginas e, se uma página falhar, as que ainda não começaram não são enviadas
- Quando a revisão pede outra tarja (nome ou área marcados), as páginas digitalizadas do original não são lidas de novo por OCR; a conferência do arquivo final continua lendo tudo

### Anonimização

- Nomes quebrados por texto justificado e e-mails/números partidos no fim da linha passam a ser detectados na tarja
- `documento.md` é restaurado localmente a partir do mapeamento (nomes em maiúsculas)

### Instalação no Linux

- Menu do Dolphin aparece só para os formatos aceitos (PDF, DOCX, DOTX, DOCM, DOC, ODT, OTT, RTF, TXT, HTML) e usa ícone de cadeado em "Converter e anonimizar"
- Instaladores corrigidos: pasta do projeto calculada certo e atalho do menu de aplicativos gerado a partir de modelo, sem caminhos fixos de usuário (BUG-015)

### Correções do segundo teste real

- OCR só na imagem: o texto digital é tirado de uma cópia antes da leitura, imagem sem tinta (timbre claro) não passa pelo Tesseract e as páginas são lidas em paralelo (PERF-2)
- Placeholders deformados pelo MinerU (`[PEssoA_003]`) são consertados, e a restauração volta a funcionar (MD-4)
- Limpeza do Markdown: `R\$`, numerais romanos unicode, ": :", espaços duplos, títulos longos demais, parágrafos quebrados (MD-3)
- Trechos jurídicos em maiúsculas não viram mais PESSOA (ANON-009); perfis "@usuario" viram `[PERFIL_n]` (ANON-010); nomes após parentesco são detectados (ANON-011)
- Botões "Abrir Anonimizado" e "Abrir Pasta": desativados com dica quando o arquivo não existe, abertos pelo Qt (Wayland) e com aviso de falha (BUG-014)

### Correções da guia DARE (REAL-2)

- Bloco da linha digitável ("98765432101-8") não é mais tomado por CPF ou telefone; a guia DARE-SP e o comprovante de pagamento não bloqueiam mais o envio

### Correções do teste real (REAL-1)

- Números de documento (CPF, CNPJ, RG, CEP, telefone, conta) não são mais detectados dentro de códigos maiores: protocolo do e-SAJ e número do processo sem pontuação deixavam de bloquear o envio
- Número do processo preservado também sem pontuação (20 dígitos) e com espaços inseridos pelo OCR
- Páginas com texto digital e imagem grande (timbre): a tarja usa o texto digital (posição exata) e o OCR juntos

### Diagnóstico

- `python cli.py --diagnostico ARQUIVO.pdf`: quando a conferência bloqueia o envio, explica por que cada dado não foi tarjado (página, trecho mascarado, fonte, tipo de texto, resultado da busca), sem mostrar dados pessoais
- A mensagem de bloqueio indica o comando de diagnóstico

### Etapa 8 — DOCX no MinerU (opcional)

- Opção "Usar o MinerU também para DOCX/ODT" (janela; `--mineru-docx` na CLI), desmarcada por padrão: sem ela, nada muda
- DOCX tarjado direto no arquivo: corpo, cabeçalhos, rodapés e notas, inclusive dados partidos entre trechos de formatação; o formato do primeiro trecho é mantido
- Removidos antes do envio: alterações controladas (texto excluído e autor), comentários, metadados (autor, título), links `mailto:`; imagens viram `[IMAGEM_n]`
- Conferência de todo o pacote DOCX (texto, atributos, relações) bloqueia o envio se sobrar dado
- Revisão do DOCX mostra o texto tarjado no lugar das páginas; ODT e DOC viram DOCX pelo LibreOffice antes da tarja
- `lxml` passa a ser dependência explícita

### Etapa 7 — PDF digitalizado

- Páginas digitalizadas (ou com imagem grande) deixam de ser recusadas: o OCR local (Tesseract) localiza os dados, a tarja apaga os pixels e uma segunda leitura por OCR confere antes da revisão
- Tesseract chamado direto, em dois modos (psm 3 e psm 11): o OCR embutido do PyMuPDF pulava tabelas (OCR-1) e era ~5x mais lento
- Busca tolerante a ruído de OCR: aspas e travessões grudados ("—“Matos"), "@" lido como "Q", "&" ou "©"
- Revisão (tela e CLI) avisa as páginas lidas por OCR; a janela mostra "Lendo página digitalizada n de N"
- Sem Tesseract com português, o PDF digitalizado continua recusado, com instrução de instalação

### Etapa 6 — papéis e restauração

- Placeholders com o papel processual: `[REQUERENTE_001]`, `[REQUERIDO_001]`, `[TESTEMUNHA_001]`, `[ADVOGADO_001]` (nome seguido de OAB ou "advogado(a)"); sem papel conhecido, `[PESSOA_n]`
- Novos rótulos reconhecidos: Requerida, Autora, Reclamante, Reclamado(a), Inventariante, Outorgante, Outorgado(a), entre outros
- "Restaurar resposta da IA": cole a resposta e, com o `_mapa.yml`, os placeholders voltam a ser os dados reais (também na CLI: `--restaurar resposta.md --mapa documento_mapa.yml`); aceita placeholders reescritos pela IA ("Requerente_1") e devolve nomes com iniciais maiúsculas

### Etapa 5 — revisão antes do envio

- Tela de revisão entre a tarja e o envio: páginas como vão ao MinerU, resumo do que foi tarjado, possíveis nomes não confirmados (marque para tarjar) e páginas com imagem (SEC-012, DECISION-017)
- Tarja manual: desenhe áreas sobre assinaturas, carimbos e fotos; viram `[OCULTO_n]` com texto e imagem removidos (SEC-011)
- O envio é recusado sem revisão aprovada; cancelar não envia nada; vale para a janela e para o menu do Dolphin
- CLI: mostra a revisão no terminal e só envia com `--confirmar`; `--tarjar "TEXTO"` tarja suspeitas (código de saída 3 quando nada foi enviado)

### Correções de formatos

- DOCX volta a funcionar: dependência `markitdown[docx]` (BUG-012); tabelas de DOCX sem cabeçalho marcado não saem mais quebradas (MD-2)
- ODT, OTT, DOC, DOT, DOTX, DOCM e RTF convertidos localmente pelo LibreOffice em segundo plano: cópia DOCX temporária e perfil temporário, apagados no fim (BUG-013)
- Formato sem conversor, ou LibreOffice ausente, dá mensagem clara ("salve como PDF ou DOCX") em vez de erro técnico

### Etapa 4 — Markdown e opções da interface

- Limpeza do Markdown devolvido: blocos ```txt em parágrafos, placeholders repetidos, numeração de página e cabeçalhos/rodapés repetidos (mantidos na primeira página) (MD-1)
- Caixa "YAML" gera `_mapa.yml`; caixa "Diagnósticos" controla o `_validation.json`, que deixa de ser gravado por padrão na janela (OBS-2)
- A janela encontra o YAML gerado (BUG-011)
- Modo "Gerar Markdown" usa o pipeline oficial: DOCX convertido localmente também nesse modo (SEC-010)

### Etapa 3 — nomes por regras

- Nome na qualificação das partes ("MARIA SILVA, brasileira, casada") e nome iniciado por prenome conhecido são detectados sem rótulo (ANON-003)
- Cada nome é substituído em todas as ocorrências, inclusive "Prenome Sobrenome" e "Sra. Sobrenome", com o mesmo placeholder
- Empresa que contém nome de pessoa vira `[EMPRESA_n]` (ANON-007)
- Lista inicial de prenomes em `src/document_pipeline/first_names.py`, a ampliar com dados do IBGE

### Etapa 2 — anonimização e validação

- OAB detectada em todas as formas comuns ("OAB/SP 123.456", "sob o nº", "123.456/SP"); placa, PIS/NIT/PASEP e CNH quando há rótulo (ANON-001)
- Endereços com número de milhar, "s/n", "km", "R.", nomes com número ou abreviação passam a ser anonimizados por inteiro (ANON-004)
- Falsos positivos de pessoa após rótulo processual eliminados ("O autor pede tutela") (OBS-4)
- Títulos jurídicos em maiúsculas não viram mais PESSOA ("AÇÃO DE COBRANÇA", "EXCELENTÍSSIMO SENHOR...") (OBS-7)
- `_validation.json` não grava mais o dado pessoal em claro (OBS-1); a validação verifica todas as linhas e reconhece OAB (OBS-3)
- Download do Markdown sem charset não quebra mais e preserva os acentos (OBS-5)
- Teste de ponta a ponta com petição fictícia completa
- Número de processo mantido no texto, com teste (DECISION-016)

### Organização

- Registro de bugs em `docs/BUGS.md` e testes de não regressão em `tests/regression/`
- Regras de desenvolvimento em `AGENTS.md` (lido também pelo `CLAUDE.md`) e próximas etapas em `docs/ROADMAP.md`
- Documentos de fases anteriores movidos para `docs/historico/`; `DECISIONS.md` movido para `docs/`
- Removidos: árvore v1 (`anonymizer/`, `converters/`, `processors/`, `exporters/`), `experiments/`, `src/config/`, benchmark (`src/benchmark/`, scripts e testes) e motores locais não usados (PyMuPDF, MarkItDown, Docling, OCR vazio)
- README corrigido: descrevia spaCy, LegalContextRecognizer e detecção de OAB/placa/NIT no caminho oficial, que usa só regras
- Manifesto Flatpak passa a copiar `src/` em vez da árvore v1

---

## [3.3.0] - 2026-07-20

Sprint 3.3 — UX e Limpeza da Saída.

### Saída

- Saída padrão contém apenas `.md` e `_anon.md`
- YAML desmarcado por padrão
- Checkbox "Exportar diagnósticos" (desmarcado por padrão)
- Diagnósticos em subpasta `diagnostics/` (quality.json, validation.json)
- Nenhum JSON gerado no modo padrão

### Arquivos Modificados

- `ui/main_window.py` — Checkbox diagnósticos, YAML off por padrão
- `src/services/pipeline_engine.py` — Diagnósticos condicionais a `config["diagnostics"]`

---

## [3.2.0] - 2026-07-20

Sprint 3.2 — Correção Guiada por Evidências.

### Anonimização

- `SpacyConnector` registrado no pipeline de produção
- Fluxo: RegexConnector → SpacyConnector → LegalContextRecognizer
- Pessoas, organizações e localizações agora são anonimizadas via spaCy NER

### Formatação

- Heurísticas de markdown no `PyMuPDFConnector`
- Títulos (linhas maiúsculas, padrão jurídico) → `# Title` / `## Title`
- Sub-itens (4.1, 5.2) → `- 4.1 item`
- Itens numerados → `1. item`

### Resultados

| Métrica | Antes | Depois |
|---------|-------|--------|
| Formatação média | 79.9% | 100.0% |
| Anonimização média | 66.7% | 88.8% |
| contrato_consultoria (fmt) | 66.7% | 100.0% |

### Arquivos Modificados

- `ui/app.py` — Import e registro de `SpacyConnector`
- `src/connectors/local/pymupdf_connector.py` — `_aplicar_heuristicas_markdown()`
- `tests/laboratory/real_cases/run_audit.py` — Pipeline completo na auditoria

---

## [3.1.0] - 2026-07-20

Sprint 3.1 — Auditoria de Conversão.

### Dataset

- `tests/laboratory/real_cases/` — 5 PDFs em 5 categorias
- Categorias: peticoes, mandados, acordaos, procuracoes, matriculas, inventarios, contratos, sentencas

### Auditoria

- Script `run_audit.py` com métricas automatizadas
- Métricas: páginas, linhas, caracteres, tempo, entidades Regex, entidades spaCy
- Scores: formatação (6 itens) e anonimização (9 itens)

### Relatórios

- `reports/case_reports/` — Relatórios por documento
- `REAL_CASES_REPORT.md` — Ranking geral

### Resultados Iniciais

- Formatação média: 79.9%
- Anonimização média: 66.7%
- Problema principal: spaCy não registrado no pipeline

---

## [3.0.0] - 2026-07-15

Sprint 8.1.0 — Estabilização Pós-Core.

### Core

- Núcleo estabilizado após validação em produção
- 305 testes passando (100%)
- Todos os linting checks passando

### Módulos Adicionados

- `LegalContextRecognizer` — 19 padrões jurídicos de detecção
- `QualityEvaluator` — Métricas de qualidade (conversão, anonimização, NER)
- `ValidationEngine` — Parecer de segurança para envio a IA

### Pipeline

- Fluxo completo: Engine → Regex → spaCy → LegalContext → Exportadores → Quality → Validation
- Saída padrão: `.md`, `_anon.md`, `.yaml`, `_quality.json`, `_validation.json`

### Validação

- 4 níveis: VERDE (90-100), AMARELO (70-89), LARANJA (50-69), VERMELHO (0-49)
- Verificações: CPF, CNPJ, Processo, RG, OAB, Telefone, Email, URL, IP
- Entidades NER: Pessoas, Empresas, Locais

### Qualidade

- Métricas de conversão: caracteres, palavras, linhas, páginas, tempo
- Cobertura Regex: % de entidades anonimizadas
- Cobertura NER: detecção de entidades nomeadas
- Score geral composto

### Correções

- Botões "Copiar" funcionando corretamente
- Regex OAB expandida (OAB/SP, OAB-SP, OAB nº)
- Regex Telefone expandida (+55, formatos variados)
- Instrumentação DEBUG para anonimização

### Testes

- 305 testes (100% passando)
- Testes para LegalContextRecognizer, QualityEvaluator, ValidationEngine

---

## [2.0.0] - 2026-07-14

Sprint 3.0.0 — Integração Experimental do Docling.

### Engines

- `DoclingEngine` integrado (`src/engines/docling_engine.py`)
- Benchmark automático com 3 engines: PyMuPDF, MarkItDown, Docling
- Métricas jurídicas: processos, CPFs, CNPJs, artigos, datas, valores

### Benchmark Resultados

- PyMuPDF: 0.032s, 6,380 caracteres — MAIS RÁPIDO
- Docling: 9.379s, 6,599 caracteres — MAIS CARACTERES
- Detecção de entidades: idêntica entre engines

### Testes

- 162 testes (100% passando)

---

## [1.2.1] - 2026-07-14

Sprint 1.2.1 — Unificação da Pipeline de Conversão e Anonimização.

### Arquitetura

- Pipeline unificada: Conversão → Regex → spaCy → Exportação
- `AnonymizationState` enum substitui booleano `anonymized`
- `PipelineEngine` orquestra conversão + anonimização em sequência
- Exportadores simplificados (apenas salvam conteúdo processado)

### Correções

- `AnonymizedMarkdownExporter` não aplica mais anonimização internamente
- `YAMLExporter` retorna `None` quando não há mapping (não lança exceção)

### Testes

- 146 testes (100% passando)
- Novos testes de integração: pipeline unificada, estados de anonimização

---

## [1.1.0] - 2026-07-14

Sprint 1.1.0 — Arquitetura de Motores de Conversão.

### Arquitetura

- Interface `ConversionEngine` criada (`src/engines/base.py`)
- `PyMuPDFEngine` implementado via delegação ao `PyMuPDFConnector`
- `MarkItDownEngine` implementado via delegação ao `MarkItDownConnector`
- `EngineRegistry` criado para gerenciar motores de conversão
- Placeholders: `MinerUEngine`, `OCREngine`

### Testes

- 28 novos testes para engines e registry
- 139 testes totais

### Documentação

- `docs/ENGINE_ARCHITECTURE.md` — guia de arquitetura dos motores

---

## [1.0.1] - 2026-07-14

Sprint 1.0.1 — Consolidação da Release.

### Documentação

- Documentação consolidada em docs/
- README.md atualizado com arquitetura completa
- CHANGELOG.md revisado e padronizado
- docs/PROJECT_STATE.md criado
- docs/LIMITACOES.md expandido com limitação de anonimização
- docs/ROADMAP_1.1.md revisado

### Organização

- Estrutura de diretórios verificada e documentada
- Módulos legados identificados (converters/, processors/, anonymizer/, exporters/)
- Código morto e imports não utilizados catalogados

### Testes

- 110 testes (105 unitários + 5 integração) — 100% passando

---

## [1.0.0] - 2026-07-09

Release estable da versão 1.0 do EraserID.

### Funcionalidades

- Conversão automática para Markdown
- Anonimização híbrida (Regex + spaCy NER)
- Detecção de: CPF, CNPJ, RG, OAB, Email, Telefone, Processo, Placas
- Detecção de: Nomes de pessoas, Empresas, Endereços (via spaCy)
- Processamento individual ou em lote
- Drag & Drop nativo
- Cópia direta para área de transferência
- Exportação: Markdown original, Markdown anonimizado, YAML
- Interface desktop com tema nativo Qt/KDE
- Persistência de configurações
- Funcionamento 100% offline

### Anonimização Híbrida

- Regex para dados estruturados (CPF, CNPJ, Email, etc.)
- spaCy NER para entidades textuais (Pessoas, Empresas, Locais)
- Sistema de exclusão para falsos positivos
- Estatísticas detalhadas de anonimização

### Correções

- Bug crítico: QTableWidgetItem import ausente
- Bug crítico: Configuração de exportação incompatível
- Bug crítico: Markdown anonimizado não era exportado

### Testes

- 105 testes unitários (100% passando)
- 5 testes de integração para exportação
- Cobertura: 72%

### Limitações Documentadas

- PDFs baseados em imagem exigem OCR
- PDFs com múltiplas colunas podem gerar Markdown desorganizado
- Documentos muito diagramados podem exigir motores especializados

---

## [1.0.0-rc2] - 2026-07-09

Sprint RC-1 — Auditoria Final da Release Candidate.

### Auditoria

- Auditoria funcional completa realizada
- Todos os fluxos principais validados
- Interface revisada e validada
- Checklist de regressão executado (8/8 funcionalidades OK)

### UX

- Tabela de resultados detalhada (Arquivo, Status, Tempo, Observações)
- Mensagens de erro amigáveis para usuário final
- Nota sobre estratégias de extração no diálogo "Sobre"
- Layout simplificado e profissional

### Ambiente

- Ambiente de desenvolvimento padronizado (VS Code + Ubuntu distrobox)
- Script run-dev.sh para inicialização rápida

### Testes

- 92 testes unitários (100% passando)
- Cobertura: 72%

### Pendências Identificadas

- 3 bugs médios (código morto)
- 5 melhorias futuras
- Nenhum bug crítico

---

## [1.2.0-rc1] - 2026-07-07

Sprint 5 — Consolidação da Nova Arquitetura.

### Arquitetura

- Workers migrados para usar ProcessingService exclusivamente
- Removida dependência de módulos legados (processors/, converters/, anonymizer/, exporters/)
- Adicionado DocumentValidator para detecção de documentos vazios/sem texto
- Pipeline Engine validado como único caminho de processamento

### Conectores

- Framework de connectors pronto para novas integrações
- Infrastructure para MinerU, OCR, NER preparada

### Testes

- 72 testes unitários (100% passando)
- Cobertura: 68%
- Novos testes: document_validator
