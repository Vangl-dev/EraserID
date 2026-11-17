# EraserID

![EraserID](resources/screenshots/main-window.png)

Aplicativo desktop que converte processos e peças jurídicas em Markdown **sem dados
pessoais**, prontos para análise por IA (economizando tokens e respeitando a LGPD).

**Nenhum dado pessoal sai do computador.** A conversão de PDF usa o MinerU (nuvem),
mas ele só recebe o documento depois de tarjado no computador e revisado por você.
A detecção dos dados é feita por regras, sem outra IA.

## Como funciona

```
PDF ──► tarja no computador ──► revisão (você aprova) ──► MinerU ──► limpeza ──► 2ª anonimização
          │                                                                         │
          └─ OCR local nas páginas digitalizadas                     documento_anon.md ◄─┘
```

1. **Tarja local.** Os dados pessoais são encontrados e **removidos do PDF** (não apenas
   cobertos), e cada um vira um placeholder: `[REQUERENTE_001]`, `[CPF_001]`,
   `[ADVOGADO_001]`. Metadados, anexos, links e o nome do arquivo são descartados.
   Páginas digitalizadas são lidas por OCR local (Tesseract) só para localizar os dados.
2. **Conferência.** O PDF tarjado é lido de novo; se sobrar algum dado detectado, o envio é bloqueado.
3. **Revisão.** Uma tela mostra as páginas exatamente como vão ao MinerU, o que foi
   tarjado, os possíveis nomes não confirmados e as páginas com imagem. Você marca o
   que escapou, desenha áreas sobre assinaturas e carimbos e clica em **Aprovar e enviar**.
   Cancelar não envia nada.
4. **MinerU** converte o PDF tarjado em Markdown, preservando tabelas e estrutura.
5. **Limpeza e segunda anonimização** no Markdown devolvido, no computador.

## Uso na janela

1. Arraste o documento para a janela (ou clique em **Selecionar Arquivo**).
2. Em **Opções de exportação**, escolha o que gerar (veja [Saídas](#saídas)). Mantenha
   **Markdown anonimizado** marcado: é o arquivo para enviar à IA.
3. Clique em processar. Em PDFs digitalizados, a janela mostra "Lendo página digitalizada n de N".
4. Confira a **tela de revisão** e aprove.
5. Ao final, use **Abrir Anonimizado**, **Abrir Markdown** ou **Abrir Pasta**.

### Restaurar a resposta da IA

A IA responde usando os placeholders ("[REQUERENTE_001] deve…"). No botão
**Restaurar resposta da IA**, escolha o `documento_mapa.yml`, cole a resposta e
receba o texto com os dados reais, só no computador. O mapa é gerado com a opção
**YAML** marcada.

### DOCX no MinerU (opcional)

Por padrão, DOCX, ODT e DOC são convertidos no computador, sem envio. Com
**Usar o MinerU também para DOCX/ODT**, o DOCX é tarjado no próprio arquivo
(corpo, cabeçalhos, rodapés e notas); alterações controladas, comentários,
metadados e links `mailto:` são removidos, as imagens viram `[IMAGEM_n]`, e a
revisão mostra o texto como vai ao MinerU. ODT e DOC viram DOCX pelo LibreOffice antes.

## Formatos

| Formato | Conversão |
|---------|-----------|
| PDF digital | MinerU, após tarja local e revisão |
| PDF digitalizado (imagem) | OCR local localiza os dados, a tarja apaga os pixels e uma segunda leitura confere; depois MinerU. Sem Tesseract, é recusado |
| DOCX, TXT, HTML | Local, sem envio (anonimizado no Markdown). DOCX vai ao MinerU só com a opção acima |
| ODT, OTT, DOC, DOT, DOTX, DOCM, RTF | Local, via LibreOffice (cópia temporária em DOCX, apagada no fim). Sem LibreOffice, salve como PDF ou DOCX |

## Saídas

Salvas ao lado do documento de origem (ou na pasta escolhida na janela):

| Arquivo | Conteúdo | Quando |
|---------|----------|--------|
| `documento_anon.md` | Markdown anonimizado, **para enviar à IA** | "Markdown anonimizado" marcado |
| `documento.md` | Markdown com os dados reais, restaurados no computador | "Markdown original" marcado |
| `documento_mapa.yml` | Mapa placeholder ↔ dado original. **Contém dados pessoais em claro:** nunca envie à IA | "YAML" marcado |
| `documento_validation.json` | Resultado da validação final (sem dados pessoais) | "Diagnósticos" marcado; a CLI e o Dolphin sempre geram |

O Markdown devolvido pelo MinerU é limpo antes de salvo: blocos de código em volta
de parágrafos, numeração de página, cabeçalhos e rodapés repetidos (mantidos na
primeira página), parágrafos quebrados, `R\$`, numerais romanos unicode e
placeholders que o MinerU leu deformados.

## O que é anonimizado

Detecção por regras, no computador (`src/document_pipeline/anonymize.py`):

- **Documentos:** CPF, CNPJ, RG, OAB, CEP, telefone, conta bancária; placa, PIS/NIT/PASEP e CNH quando acompanhados do rótulo
- **Contato:** e-mail e perfil de rede social (`@usuario`)
- **Endereços:** rua, avenida, travessa etc. com número, complemento e bairro
- **Nomes:**
  - após tratamento (Sr., Sra., Dr., Dra.) ou rótulo processual (Requerente, Réu, Testemunha, Reclamante, Inventariante…)
  - após parentesco (avó, tia, genitora, cônjuge, herdeiro, "falecimento de"…)
  - na qualificação das partes ("MARIA SILVA, brasileira, casada")
  - iniciados por prenome frequente no Brasil (`first_names.py`)
  - em maiúsculas com três ou mais palavras, exceto títulos e trechos jurídicos
- **Empresas** que contêm o nome de uma pessoa do documento

Cada nome é substituído em todas as ocorrências, inclusive formas curtas
("Mariana Ferreira", "Sra. Ferreira"), e recebe o **papel** quando há rótulo:
`[REQUERENTE_001]`, `[REQUERIDO_001]`, `[TESTEMUNHA_001]`, `[ADVOGADO_001]`.

**Preservados:** leis, artigos, tribunais, valores, datas e o número do processo
(processos são públicos por padrão, DECISION-016).

Os limites conhecidos estão em [docs/LIMITACOES.md](docs/LIMITACOES.md) e
[docs/BUGS.md](docs/BUGS.md). A revisão antes do envio existe para eles.

## Instalação

### Linux

```bash
git clone https://github.com/Vangl-dev/EraserID.git
cd EraserID
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./run.sh
```

Atalho no menu: `cd packaging/linux && ./install.sh`.

### Windows

O executável está na página de Releases do GitHub, ou como artefato na aba
[Actions](https://github.com/Vangl-dev/EraserID/actions).

### Programas do sistema

Usados no computador (nada vai para a nuvem):

| Programa | Para quê | BigLinux/Manjaro | Ubuntu (inclusive o distrobox do `run-dev.sh`) | Windows |
|----------|----------|------------------|------------------------------------------------|---------|
| Tesseract + português | PDFs digitalizados | `sudo pacman -S tesseract tesseract-data-por` | `sudo apt install tesseract-ocr tesseract-ocr-por` | instalador "Tesseract at UB Mannheim", com o idioma Portuguese |
| LibreOffice | ODT, DOC, DOTX, RTF | `sudo pacman -S libreoffice-still` | `sudo apt install libreoffice-writer` | instalador do site do LibreOffice |

O `run-dev.sh` roda dentro do Ubuntu do distrobox: os programas instalados no
BigLinux não aparecem lá dentro, então instale-os também no distrobox.

### Chave da API do MinerU

Crie o `.env` a partir do `.env.example` e preencha `MINERU_API_KEY`. Nunca inclua
a chave no código ou no git. Sem chave, o app usa a Agent API do MinerU, sujeita a
limites por IP.

## Linha de comando

```bash
source .venv/bin/activate

# Revisar um PDF: tarja, mostra o resumo e as suspeitas, e NÃO envia (código de saída 3)
python cli.py documento.pdf

# Enviar depois de revisar (e tarjar também uma suspeita)
python cli.py --confirmar --tarjar "Nome Que Escapou" documento.pdf

# Só o Markdown original (sem gerar o anonimizado)
python cli.py --markdown --confirmar documento.pdf

# Enviar também DOCX/ODT/DOC ao MinerU (tarjados no próprio arquivo e revisados)
python cli.py --mineru-docx --confirmar contrato.docx

# Trocar os placeholders da resposta da IA pelos dados reais (grava resposta_restaurada.md)
python cli.py --restaurar resposta.md --mapa documento_mapa.yml

# Explicar por que a tarja de um PDF foi bloqueada, sem mostrar dados pessoais
python cli.py --diagnostico documento.pdf

# Outras opções: --output PASTA, vários arquivos (*.pdf), --verbose
```

### Quando o envio é bloqueado

Se a conferência encontrar dados no PDF tarjado, o envio é bloqueado e nada sai do
computador. O `--diagnostico` mostra, para cada dado, a página, o trecho
**mascarado** (letras viram `x`/`X`, dígitos viram `9`), a fonte e o que a busca
encontrou. O relatório pode ser compartilhado para investigar o problema sem expor dados.

## Integração com o Dolphin (KDE)

```bash
cd packaging/linux
./install-servicemenu.sh
```

No Dolphin, clique com o botão direito no documento, escolha **EraserID** e depois:

- **Converter para Markdown**: só o Markdown original
- **Converter e anonimizar**: Markdown, anonimizado e validação

A janela de progresso mostra as etapas e abre a **mesma tela de revisão** antes do
envio. Para desinstalar: `rm ~/.local/share/kio/servicemenus/EraserID.desktop && kbuildsycoca6`.

## Desenvolvimento

As regras do projeto (para pessoas e IAs) estão em [AGENTS.md](AGENTS.md). Em resumo:

- Nenhum dado pessoal sai do computador; o MinerU é a única IA do fluxo.
- Testes só com dados fictícios; nunca com documentos reais.
- Todo bug tem um ID em [docs/BUGS.md](docs/BUGS.md) e um teste de não regressão em `tests/regression/`.

```bash
.venv/bin/python -m pytest -q tests/unit tests/integration tests/regression
```

Os testes reais de OCR e LibreOffice rodam quando esses programas estão instalados.

Ambiente de desenvolvimento: VS Code no BigLinux e execução no Ubuntu via distrobox
(`./run-dev.sh`), para manter um Python 3.12 estável separado do sistema.

### Estrutura

```
EraserID/
├── main.py, cli.py, app_info.py
├── AGENTS.md                     # Regras de desenvolvimento
├── src/
│   ├── document_pipeline/        # Caminho oficial
│   │   ├── redact.py             # Tarja do PDF e conferência
│   │   ├── ocr.py                # OCR local (Tesseract) das páginas digitalizadas
│   │   ├── redact_docx.py        # Tarja direto no DOCX (opcional)
│   │   ├── review.py             # Pedido e decisão da revisão
│   │   ├── anonymize.py          # Detecção por regras e placeholders
│   │   ├── first_names.py        # Prenomes e contextos que não são pessoa
│   │   ├── normalize.py          # Limpeza do Markdown
│   │   ├── validate.py           # Validação final
│   │   ├── restore.py            # Restauração da resposta da IA
│   │   └── diagnose.py           # Diagnóstico mascarado
│   ├── engines/mineru_engine.py  # Único ponto de envio externo (exige revisão)
│   ├── connectors/local/         # Conversão local (MarkItDown, LibreOffice)
│   ├── services/                 # PipelineEngine, ProcessingService
│   └── …                         # core, registries, resolver, policies, workflows, exporters
├── ui/                           # Janela principal, tela de revisão, restauração, Dolphin
├── tests/                        # unit, integration, regression, fixtures fictícias
├── docs/                         # BUGS, ROADMAP, DECISIONS, LIMITACOES, historico/
└── packaging/                    # Windows (PyInstaller), Linux, Flatpak
```

### Build automático

O GitHub Actions gera o executável Windows em push e pull request para `master`
ou `main` (e manualmente, via `workflow_dispatch`): aba
[Actions](https://github.com/Vangl-dev/EraserID/actions), workflow "Build Windows",
artefato `EraserID-Windows-<versão>.zip`.

O workflow serve a outros apps da suíte VanglDev: copie
`.github/workflows/build-windows.yml`, crie `app_info.py` (`APP_NAME`, `APP_VERSION`)
e `packaging/windows/<app>.spec`.

## Licença

Copyright (C) 2026 Vanessa GLdev

Este programa é software livre, distribuído sob a **GNU Affero General Public
License, versão 3 ou posterior** (AGPL-3.0-or-later). Veja o arquivo
[LICENSE](LICENSE).

A AGPL é obrigatória aqui porque o projeto usa o
[PyMuPDF](https://pymupdf.readthedocs.io/), que é distribuído sob AGPL-3.0.
