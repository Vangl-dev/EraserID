# DECISIONS

## Visão Geral

Este documento registra todas as decisões arquiteturais e técnicas do projeto.

---

### DECISION-001: Adotar MétodoDev como Framework de Desenvolvimento

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
O EraserID foi desenvolvido sem um framework de processo definido. Não há testes, a documentação é mínima e a arquitetura possui acoplamentos que dificultam manutenção e evolução.

#### Decisão
Adotar o framework MétodoDev como padrão de desenvolvimento para o EraserID, seguindo a AI_CONSTITUTION.md e todos os protocolos definidos.

#### Consequências
- Criação de toda estrutura de documentação obrigatória
- Implementação de testes (TDD a partir da Sprint 2)
- Refatoração incremental do código para seguir princípios de Clean Architecture
- Commits semânticos e checklists obrigatórios

#### Alternativas Consideradas

**Alternativa 1: Manter processo informal**
- Prós: Sem overhead inicial
- Contras: Dívida técnica crescente, sem garantia de qualidade
- Por que rejeitada: Não escala, já causou problemas (0% testes, acoplamento)

**Alternativa 2: Criar framework próprio**
- Prós: Totalmente customizado
- Contras: Reinventar a roda, tempo perdido
- Por que rejeitada: MétodoDev já resolve o problema

---

### DECISION-002: Manter Funcionalidades Existentes Intactas

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
Durante a migração para MétodoDev, é essencial preservar todas as funcionalidades existentes.

#### Decisão
Nenhuma funcionalidade existente será removida ou alterada durante a Sprint 1. A migração será incremental e preservativa.

#### Consequências
- Reorganização de arquivos sem quebra de funcionalidade
- Testes de regressão antes e depois de cada movimentação
- Documentação do estado atual antes de qualquer mudança

---

### DECISION-003: Arquitetura com Interfaces e Adapters

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** MiMoCode

#### Contexto
O código atual possui acoplamento direto com bibliotecas (PyMuPDF, markitdown, PyYAML). Isso dificulta substituição e testes.

#### Decisão
Projetar arquitetura baseada em interfaces (Protocol/ABC) para todos os módulos, permitindo:
- Substituição de implementações sem alterar o núcleo
- Testes com mocks
- Integração futura com serviços externos

#### Consequências
- Criação de módulo `core/` com interfaces puras
- Módulos de implementação em `adapters/`
- Núcleo depende apenas de abstrações

#### Alternativas Consideradas

**Alternativa 1: Manter acoplamento direto**
- Prós: Sem refatoração necessária
- Contras: Impossível testar, substituir ou estender
- Por que rejeitada: Viola princípios de Clean Architecture

**Alternativa 2: Dependency Injection completa**
- Prós: Máxima flexibilidade
- Contras: Complexidade excessiva para app desktop
- Por que rejeitada: Over-engineering para o escopo atual

---

### DECISION-004: Pipeline Configurável

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** MiMoCode

#### Contexto
O pipeline atual é fixo: converter → anonimizar → exportar. Não permite adicionar OCR, processamento remoto ou outras etapas.

#### Decisão
Projetar pipeline baseado em etapas composáveis (chain of responsibility), onde cada etapa é uma implementação de uma interface comum.

#### Consequências
- Etapas podem ser reordenadas, adicionadas ou removidas
- Novas funcionalidades (OCR, serviços externos) são apenas novas etapas
- Configuração do pipeline via arquivo ou interface

---

### DECISION-005: MVVM na UI (Sem Controllers)

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
A proposta inicial incluía camada Controllers. PySide6 já fornece signals/slots nativamente, tornando Controllers redundantes.

#### Decisão
Adotar MVVM simplificado: Views observam ViewModels via signals/slots. Sem camada Controllers intermediária.

#### Consequências
- Menos uma camada para manter
- Padrão natural do PySide6
- LexProof já usa MVVM (consolidado no ecossistema)
- Testabilidade: ViewModels testáveis sem instanciar UI

---

### DECISION-006: Nomenclatura Connector (vs Provider)

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
"Provider" é genérico e confunde com "cloud provider". O componente conecta o sistema a uma fonte externa.

#### Decisão
Usar **Connector** para representar componentes que conectam o sistema a fontes de processamento (PyMuPDF, Marker, Mistral OCR, etc.).

#### Consequências
- Nome preciso e intuitivo
- Diferencia de "adapter" (normalização de resultados)
- Alinhado com padrões de integração (Kafka Connect, etc.)

---

### DECISION-007: EventBus Limitado a Comunicação

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
EventBus sem limites claros vira "god object" onde regras de negócio se espalham por eventos.

#### Decisão
EventBus é sistema de notificação. Escopo permitido:
- Comunicação (pipeline started/completed)
- Progresso (progress updated)
- Notificações da UI (status changed, log entry)
- Atualização da interface (results ready, stats updated)

Escopo proibido:
- Tomar decisões de negócio
- Transformar dados
- Validar regras
- Acionar pipelines
- Substituir chamadas diretas a services

#### Consequências
- Regras claras de uso
- Sem loops de eventos
- Handlers leves e rápidos
- Dados imutáveis (Event frozen)

---

### DECISION-008: Capabilities para Resolução de Connectors

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
Workflows dependiam de connectors específicos (MistralConnector, PyMuPDFConnector). Substituição exigia modificar workflows.

#### Decisão
Workflows declaram **capabilities requeridas** (OCR, MARKDOWN, LAYOUT, etc.). CapabilityResolver resolve qual connector atende, combinando capabilities com policies.

#### Consequências
- Workflows完全 desacoplados de connectors
- Substituição transparente (novo connector = declarar capabilities)
- Resolução automática pelo sistema
- Extensibilidade sem modificar workflows existentes

---

### DECISION-009: Policies para Decisões de Processamento

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
O sistema precisa de regras configuráveis para decidir como processar (preferência local, proibição remota, confirmação obrigatória).

#### Decisão
Criar camada **Policies** desacoplada de workflows e connectors. Policies avaliam connectors e retornam aprovado/rejeitado.

Tipos de policies:
- **LocalPreferencePolicy:** Prefere local sobre remoto
- **RemoteProhibitionPolicy:** Proíbe serviços externos
- **ConfirmationRequiredPolicy:** Exige confirmação do usuário

#### Consequências
- Regras de processamento configuráveis
- Policies não conhecem workflows nem connectors
- PolicyEngine aplica todas as policies ativas
- Modo restritivo, moderado ou flexível

---

### DECISION-010: Registries como Catálogos Puros

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
Registries originalmente faziam catalogação E resolução. Isso violava o princípio de responsabilidade única.

#### Decisão
Registries são catálogos puros — armazenam e listam implementações. Resolução é responsabilidade do CapabilityResolver.

#### Consequências
- Registries simples e testáveis
- Resolver combina registry + policies
- Separação clara de responsabilidades
- Facilita auto-discovery futura

---

### DECISION-011: Fase 2 — Plataforma de Processamento Documental

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
Fase 1 (migração arquitetural) concluída. Framework de Connectors implementado e validado com 72 testes.

#### Decisão
Iniciar Fase 2 com foco em:
- Sprint 6: MinerU Online (validação da arquitetura com connector remoto)
- Sprint 7: Processamento inteligente de PDFs
- Sprint 8: NER para documentos jurídicos brasileiros
- Sprint 9: Expansão do ecossistema de Connectors

#### Consequências
- Validação da arquitetura com caso real (MinerU)
- Expansão para processamento remoto
- Integração com serviços de NER
- Extensibilidade para novos connectors

---

### DECISION-012: Pipeline Obrigatório de Privacidade

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
Connectors remotos enviam dados para serviços externos. É essencial garantir que nenhum envio ocorra sem análise de privacidade e confirmação do usuário.

#### Decisão
Nenhum Connector remoto poderá realizar comunicação com serviços externos sem passar obrigatoriamente pelo Pipeline de Privacidade.

Ordem obrigatória:
1. Documento
2. PrivacyAnalyzer
3. Privacy Report (quantidades, não dados)
4. Policies
5. Confirmação do usuário
6. Connector remoto

Nenhum Connector poderá contornar esse fluxo.

#### Consequências
- Segurança garantida para todos os Connectors remotos
- Usuário sempre informado antes do envio
- Arquitetura consistente e auditável

---

### DECISION-013: Princípio de Autonomia do Usuário

**Status:** Aceita
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
O EraserID é uma ferramenta de apoio. A decisão de enviar ou não um documento para um serviço externo pertence exclusivamente ao usuário (advogado).

#### Decisão
Nenhuma Policy deverá bloquear automaticamente o envio com base no conteúdo do documento. As Policies deverão apenas controlar o comportamento da aplicação (por exemplo, exigir confirmação), nunca substituir a decisão do advogado.

#### Fluxo Obrigatório
1. Documento
2. PrivacyAnalyzer
3. Privacy Report (apenas quantidades)
4. Janela de confirmação
5. Decisão do usuário
6. Connector remoto

#### Regras
- O Privacy Report deverá apenas informar os dados identificados, sem emitir julgamento
- Nenhuma mensagem deverá sugerir que o documento "pode" ou "não pode" ser enviado
- A decisão pertence exclusivamente ao advogado
- Policies controlam comportamento da aplicação, não decisão do usuário

#### Consequências
- Autonomia do profissional preservada
- Ferramenta respeita papel do advogado
- Arquitetura alinhada com realidade jurídica

---

### DECISION-014: Capability Futura — PDF Layout Preserving Anonymization

**Status:** Registrada
**Data:** 2026-07-07
**Autor:** VanglDev

#### Contexto
A opção "Anonimizar antes do envio" não está disponível para PDFs enquanto não existir mecanismo de anonimização que preserve integralmente o layout.

#### Decisão
Registrar como capability futura: **PDF Layout Preserving Anonymization**

Enquanto essa capability não existir, a aplicação NÃO deverá sugerir ao usuário que o PDF será anonimizado antes do envio.

#### Consequências
- Opção de anonimização prévia indisponível para PDFs
- Usuário ciente das limitações
- Evolução futura sem refatoração

---

### DECISION-015: Tarja local obrigatória antes do envio ao MinerU

**Status:** Aceita (2026-10-21)
**Data:** 2026-10-20
**Autor:** VanglDev

#### Contexto
O fluxo oficial enviava o documento original ao MinerU e só anonimizava o
Markdown devolvido: os dados pessoais saíam do computador. Converter
localmente com qualidade equivalente não é viável no hardware disponível.

#### Decisão
Implementar a capability da DECISION-014 para PDFs digitais: o `MinerUEngine`
tarja o PDF localmente (`src/document_pipeline/redact.py`) e envia apenas a
cópia tarjada. O envio é **bloqueado** quando:
- o arquivo não é PDF ou tem página digitalizada (imagem);
- a conferência do arquivo tarjado encontra algum dado detectado.

Esta decisão restringe a DECISION-013 para o MinerU: o bloqueio não é um
julgamento sobre o documento, e sim a impossibilidade técnica de tarjá-lo.

#### Consequências
- Nenhum dado detectado sai do computador
- DOCX, ODT, TXT e HTML são convertidos localmente
- PDFs digitalizados ficam indisponíveis até existir OCR local
- A proteção depende da detecção: dado não detectado não é tarjado

### DECISION-016: Número de processo não é anonimizado

**Status:** Aceita
**Data:** 2026-10-21
**Autor:** VanglDev

#### Contexto
A v1 anonimizava o número do processo (CNJ); o caminho oficial o preserva
(`PROTECTED_PATTERNS` em `anonymize.py`). Era preciso escolher um comportamento.

#### Decisão
O número do processo não é tratado como dado pessoal e permanece no Markdown e
no PDF enviado. Processos são públicos por padrão, e o número é necessário para
a análise e para localizar o processo.

#### Consequências
- O número do processo aparece no texto entregue à IA
- Teste de não regressão: `tests/regression/…::test_anon_002_*` e a petição
  fictícia de ponta a ponta

### DECISION-017: Revisão humana obrigatória antes do envio ao MinerU

**Status:** Aceita
**Data:** 2026-10-22
**Autor:** VanglDev

#### Contexto
As regras não pegam tudo: nome raro sem rótulo, assinatura, carimbo, foto.

#### Decisão
Todo PDF passa por revisão entre a tarja local e o envio. O `MinerUEngine`
recusa enviar sem uma revisão aprovada. Na janela e no menu do Dolphin, a
tela de revisão mostra as páginas tarjadas, o resumo, os possíveis nomes não
confirmados e as páginas com imagem, e permite marcar nomes e desenhar áreas.
Na CLI, a revisão é impressa no terminal e o envio só ocorre com `--confirmar`
(nomes extras com `--tarjar`).

#### Consequências
- Nenhum caminho do app envia sem aprovação explícita
- Processar vários PDFs exige uma aprovação por arquivo
- Nomes marcados e áreas desenhadas refazem a tarja a partir do original

### DECISION-018: OCR local só para localizar os dados

**Status:** Aceita
**Data:** 2026-10-22
**Autor:** VanglDev

#### Contexto
PDFs digitalizados eram recusados (DECISION-015): sem texto, não havia como
localizar os dados na imagem.

#### Decisão
O Tesseract, instalado no computador, lê as páginas digitalizadas só para
localizar os dados. A tarja apaga os pixels, uma segunda leitura por OCR
confere, e a revisão avisa as páginas lidas por OCR. O MinerU continua sendo a
única IA do fluxo e faz a conversão de verdade. O Tesseract é chamado direto
(dois modos de leitura), não pelo OCR embutido do PyMuPDF, que pulava tabelas.

#### Consequências
- PDFs digitalizados passam a ser aceitos quando o Tesseract com português está instalado
- Leva alguns segundos por página (três leituras)
- Erro de leitura do OCR pode deixar um dado sem tarja: a revisão é a última barreira (OCR-2)

### DECISION-019: DOCX ao MinerU só por opção, tarjado no próprio arquivo

**Status:** Aceita
**Data:** 2026-10-22
**Autor:** VanglDev

#### Contexto
DOCX, ODT e DOC são convertidos no computador e nunca vão ao MinerU. A
conversão do MinerU pode ser melhor em documentos muito diagramados.

#### Decisão
Uma opção, desmarcada por padrão, envia esses formatos ao MinerU. O DOCX é
tarjado direto no XML (sem passar por PDF); ODT e DOC viram DOCX pelo
LibreOffice antes. Alterações controladas, comentários, metadados e links
`mailto:` são removidos; imagens são removidas porque não há como revisá-las
sem as páginas. A revisão continua obrigatória e mostra o texto tarjado.

#### Consequências
- Sem a opção, nada muda: conversão local, sem envio
- Na revisão do DOCX não há tarja manual por área (não há páginas)
- Caixas de texto e imagens do DOCX não chegam ao MinerU

---

### DECISION-020: "Só converter" para PDF sem dados pessoais

**Status:** Aceita
**Data:** 2026-10-27
**Autor:** VanglDev

#### Contexto
Documentos sem dados pessoais (livros, manuais, hinários) podem ser bloqueados
pela conferência da tarja: as regras confundem nomes de autores e números com
dados pessoais. Nesse caso não há o que proteger, e o bloqueio impede a conversão.

#### Decisão
Uma opção "Só converter" envia o PDF ao MinerU sem tarja e grava só o
`documento.md`, sem anonimização, mapa ou validação. A confirmação humana
substitui a revisão da DECISION-017: a opção só vale depois de um "sim"
explícito (janela de aviso, ou `--so-converter --confirmar` no CLI). A opção
não é salva nas preferências e volta desmarcada. A janela de progresso oferece
a opção quando a conferência bloqueia o envio. A cópia enviada continua sem
metadados e com nome aleatório.

#### Consequências
- Sem a opção, nada muda: tarja, conferência e revisão continuam obrigatórias
- Só PDF; DOCX/ODT seguem o caminho de sempre
- Usar em documento com dados pessoais envia os dados: o aviso diz para nunca
  usar em peças, processos ou documentos de clientes

---

## Decisões Recentes

| Data | DECISION | Status | Resumo |
|------|----------|--------|--------|
| 2026-07-07 | DECISION-001 | Aceita | Adotar MétodoDev |
| 2026-07-07 | DECISION-002 | Aceita | Manter funcionalidades |
| 2026-07-07 | DECISION-003 | Aceita | Arquitetura com interfaces |
| 2026-07-07 | DECISION-004 | Aceita | Pipeline configurável |
| 2026-07-07 | DECISION-005 | Aceita | MVVM sem Controllers |
| 2026-07-07 | DECISION-006 | Aceita | Nomenclatura Connector |
| 2026-07-07 | DECISION-007 | Aceita | EventBus limitado |
| 2026-07-07 | DECISION-008 | Aceita | Capabilities |
| 2026-07-07 | DECISION-009 | Aceita | Policies |
| 2026-07-07 | DECISION-010 | Aceita | Registries como catálogos |
| 2026-07-07 | DECISION-011 | Aceita | Fase 2 — Plataforma |
| 2026-07-07 | DECISION-012 | Aceita | Pipeline Obrigatório de Privacidade |
| 2026-07-07 | DECISION-013 | Aceita | Princípio de Autonomia do Usuário |
| 2026-07-07 | DECISION-014 | Registrada | PDF Layout Preserving Anonymization |
| 2026-10-20 | DECISION-015 | Aceita | Tarja local obrigatória antes do MinerU |
| 2026-10-21 | DECISION-016 | Aceita | Número de processo não é anonimizado |
| 2026-10-22 | DECISION-017 | Aceita | Revisão humana obrigatória antes do envio |
| 2026-10-22 | DECISION-018 | Aceita | OCR local só para localizar os dados |
| 2026-10-22 | DECISION-019 | Aceita | DOCX ao MinerU só por opção, tarjado no arquivo |
| 2026-10-27 | DECISION-020 | Aceita | "Só converter": PDF sem dados pessoais vai sem tarja, com confirmação |

## Referências

- [AGENTS.md](../AGENTS.md) — arquitetura atual e regras de desenvolvimento
- [ROADMAP](ROADMAP.md)
- [BUGS](BUGS.md)
- [SECURITY](../SECURITY.md)
- [Documentos históricos](historico/) — inclui ARCHITECTURE.md e PROJECT_MEMORY.md antigos

---

**Última atualização:** 2026-07-07
