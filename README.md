# EraserID

![EraserID](resources/screenshots/main-window.png)

Ferramenta desktop para conversão e anonimização documental voltada à preparação de arquivos para IA, RAG e compartilhamento seguro.

## Conversão MinerU

A interface usa a pipeline oficial `tarja local → MinerU → normalização → anonimização → validação → exportação`. Configure a API criando `.env` a partir de `.env.example`; nunca inclua a chave no código ou no Git. Sem `MINERU_API_KEY`, o aplicativo utiliza a Agent API, sujeita a limites por IP.

**Placeholders com papel:** quem aparece como "Requerente: Fulano" vira `[REQUERENTE_001]`; requerido, autor, réu, testemunha, reclamante e outros papéis também; nome seguido de OAB vira `[ADVOGADO_001]`. Assim a IA entende quem é quem sem saber os nomes.

**Restaurar a resposta da IA:** no botão "Restaurar resposta da IA" (ou `python cli.py --restaurar resposta.md --mapa documento_mapa.yml`), os placeholders da resposta voltam a ser os dados reais, no computador. Requer o `documento_mapa.yml`, gerado com a opção "YAML".

**DOCX no MinerU (opcional):** por padrão, DOCX, ODT e DOC são convertidos no computador. Com a opção "Usar o MinerU também para DOCX/ODT", o DOCX é tarjado no próprio arquivo (texto, cabeçalhos, rodapés, notas), as alterações controladas, os comentários, os metadados e os links `mailto:` são removidos, as imagens viram `[IMAGEM_n]`, e a revisão mostra o texto como vai ao MinerU. ODT e DOC viram DOCX pelo LibreOffice antes.

**Revisão antes do envio:** depois da tarja, uma tela mostra as páginas como vão ao MinerU, o que foi tarjado, os possíveis nomes não confirmados e as páginas com imagem. Marque os nomes que escaparam, desenhe áreas sobre assinaturas, carimbos ou fotos e clique em "Aprovar e enviar". Cancelar não envia nada.

**Proteção de dados:** o MinerU nunca recebe o arquivo original. Antes do envio, o PDF é tarjado no computador: os dados pessoais detectados são removidos e substituídos por placeholders (`[CPF_001]`, `[PESSOA_002]`), e metadados, anexos e nome do arquivo são descartados. Se a conferência encontrar algum dado restante, o envio é bloqueado. PDFs digitalizados são lidos por OCR local (Tesseract) só para localizar os dados, que são apagados da imagem; DOCX, ODT, DOC, DOTX, RTF, TXT e HTML são convertidos localmente. A proteção cobre apenas o que o anonimizador detecta.

Para PDFs, OCR em português é habilitado. PDFs com mais de 20 páginas são agrupados em faixas de progresso, mas preservam um marcador `<!-- PAGE:N -->` por página. Por padrão, os arquivos `documento.md` e `documento_anon.md` são salvos ao lado do documento de origem; a pasta de saída pode ser escolhida na interface.

## Funcionalidades

- Conversão de PDF para Markdown pelo MinerU, com OCR em português
- Tarja local dos dados pessoais antes do envio (o MinerU só recebe o PDF tarjado)
- Segunda anonimização, sobre o Markdown devolvido, e validação final
- Conversão local de DOCX, ODT, DOC, DOTX, RTF, TXT e HTML, sem envio externo
- Processamento individual ou em lote, com Drag & Drop
- Integração com o Dolphin (KDE) e linha de comando
- Interface desktop com tema nativo Qt/KDE

## Formatos suportados

| Formato | Conversão |
|---------|-----------|
| PDF digital | MinerU, após tarja local |
| PDF digitalizado (imagem) | OCR local (Tesseract) localiza os dados, a tarja apaga os pixels e uma segunda leitura confere; depois MinerU. Sem Tesseract, é recusado |
| DOCX, TXT, HTML | Local, sem envio (os dados são anonimizados no Markdown). Com a opção "Usar o MinerU também para DOCX/ODT", o DOCX é tarjado no próprio arquivo, revisado e enviado |
| ODT, OTT, DOC, DOT, DOTX, DOCM, RTF | Local, via LibreOffice: uma cópia temporária em DOCX segue o caminho do DOCX e é apagada. Sem LibreOffice instalado, salve como PDF ou DOCX |

## Saídas geradas

- `documento.md`: Markdown com os dados originais, restaurados localmente
- `documento_anon.md`: Markdown anonimizado, para enviar à IA
- `documento_validation.json`: resultado da validação final (com "Diagnósticos"
  marcado na janela; a CLI e o menu do Dolphin sempre geram)
- `documento_mapa.yml`: mapa entre placeholder e dado original (com "YAML" marcado).
  **Contém os dados pessoais em claro:** guarde-o no computador e nunca o envie à IA.

O Markdown devolvido pelo MinerU é limpo antes de salvo: blocos de código em
volta de parágrafos, placeholders repetidos, numeração de página e cabeçalhos
ou rodapés repetidos em todas as páginas (mantidos só na primeira).

## Anonimização

A detecção é feita por regras, no computador (`src/document_pipeline/anonymize.py`):

- CPF, CNPJ, RG, CEP, e-mail, telefone e conta bancária
- Endereços (rua, avenida, travessa etc. seguidos de número)
- OAB; placa, PIS/NIT/PASEP e CNH quando acompanhados do rótulo
- Nomes após tratamento (Sr., Sra., Dr., Dra.) ou rótulo processual
  (Requerente, Requerido, Autor, Réu, Testemunha etc.)
- Nomes na qualificação das partes ("MARIA SILVA, brasileira, casada")
- Nomes que começam com prenome frequente no Brasil (lista em `first_names.py`)
- Nomes em maiúsculas com três ou mais palavras, exceto títulos jurídicos
- Empresas que contêm o nome de uma pessoa do documento

Cada nome é substituído em todas as ocorrências, inclusive formas curtas
("Mariana Ferreira", "Sra. Ferreira").

Leis, artigos, tribunais e números de processo são preservados. Cada dado vira
um placeholder (`[CPF_001]`, `[PESSOA_002]`), e o mesmo dado recebe sempre o
mesmo placeholder.

Os limites conhecidos estão
em [docs/BUGS.md](docs/BUGS.md) e [docs/LIMITACOES.md](docs/LIMITACOES.md).

## Instalação

### Linux (execução direta)

```bash
git clone https://github.com/vangldev/EraserID.git
cd EraserID
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
./run.sh
```

### Linux (atalho no menu)

```bash
cd packaging/linux
./install.sh
```

### Windows

O executável está disponível na página de Releases do GitHub.

Ou baixe o artefato mais recente na aba [Actions](https://github.com/Vangl-dev/EraserID/actions) do repositório.

### Flatpak

Em preparação.

## Uso pela CLI

O EraserID fornece uma interface de linha de comando para processamento direto.

```bash
# Ativar o ambiente virtual
source .venv/bin/activate

# Revisar um PDF: tarja, mostra o resumo e as suspeitas, e NÃO envia (código de saída 3)
python cli.py documento.pdf

# Enviar depois de revisar (e tarjar também uma suspeita)
python cli.py --confirmar --tarjar "Nome Que Escapou" documento.pdf

# Enviar também DOCX/ODT/DOC ao MinerU (tarjados no próprio arquivo e revisados)
python cli.py --mineru-docx --confirmar contrato.docx

# Trocar os placeholders da resposta da IA pelos dados reais (grava resposta_restaurada.md)
python cli.py --restaurar resposta.md --mapa documento_mapa.yml

# Converter apenas para Markdown (sem anonimização)
python cli.py --markdown documento.pdf

# Anonimizar explicitamente
python cli.py --anonymize documento.pdf

# Escolher diretório de saída
python cli.py --output ./saida documento.pdf

# Processar múltiplos arquivos
python cli.py *.pdf

# Saída detalhada
python cli.py --verbose documento.pdf
```

### Saídas geradas

| Modo | Arquivos |
|------|----------|
| `--markdown` | `documento.md` |
| `--anonymize` (padrão) | `documento.md`, `documento_anon.md`, `documento_validation.json` |

## Integração com Dolphin (KDE)

O EraserID pode ser integrado ao gerenciador de arquivos Dolphin como menu de contexto.

### Instalação do Service Menu

```bash
cd packaging/linux
./install-servicemenu.sh
```

O script instala o menu de contexto em `~/.local/share/kio/servicemenus/` e reconstrói o cache do KDE.

### Como usar

1. No Dolphin, navegue até o arquivo PDF (ou outro formato suportado)
2. Clique com o botão direito
3. Selecione **EraserID**
4. Escolha:
   - **Converter para Markdown** — converte o documento para Markdown
   - **Converter e anonimizar** — converte, normaliza, anonimiza e valida

### Janela de progresso

Quando acionado pelo Dolphin, o EraserID abre uma janela de progresso independente que:

- Aparece imediatamente ao clicar no menu
- Mostra o nome do arquivo sendo processado
- Exibe as etapas de processamento (conversão, normalização, anonimização, validação)
- Mantém barra de progresso indeterminada durante o processamento
- Informa sucesso com caminho dos arquivos gerados, ou erro com mensagem descritiva
- Fecha automaticamente após 4 segundos em caso de sucesso

### Desinstalar o Service Menu

```bash
rm ~/.local/share/kio/servicemenus/EraserID.desktop
kbuildsycoca6
```

## Estrutura do projeto

```
EraserID/
├── main.py                     # Ponto de entrada (GUI)
├── cli.py                      # Ponto de entrada (CLI)
├── app_info.py                 # Metadados e versão
├── run.sh / run-dev.sh         # Execução (direta / distrobox)
├── AGENTS.md                   # Regras de desenvolvimento (pessoas e IAs)
├── src/
│   ├── document_pipeline/      # Caminho oficial
│   │   ├── redact.py           # Tarja local do PDF antes do envio
│   │   ├── anonymize.py        # Detecção por regras e placeholders
│   │   ├── normalize.py        # Normalização do Markdown
│   │   └── validate.py         # Validação final
│   ├── engines/
│   │   └── mineru_engine.py    # Único ponto de envio externo
│   ├── services/               # PipelineEngine, ProcessingService, EventBus
│   ├── connectors/local/       # Conversão local (MarkItDown, LibreOffice)
│   ├── core/, registries/, resolver/, policies/, workflows/, exporters/, adapters/
│   ├── quality/, validation/   # Diagnósticos do caminho local
│   └── bootstrap.py
├── ui/                         # Interface (janela principal e janela do Dolphin)
├── tests/
│   ├── unit/, integration/     # Testes
│   ├── regression/             # Não regressão dos bugs de docs/BUGS.md
│   └── fixtures/               # Documentos fictícios
├── docs/
│   ├── BUGS.md                 # Registro de bugs
│   ├── ROADMAP.md              # Próximas etapas
│   ├── DECISIONS.md            # Decisões de arquitetura
│   ├── LIMITACOES.md           # Limites conhecidos
│   └── historico/              # Documentos de fases anteriores
├── scripts/                    # Launcher do Dolphin e geração de PDFs de teste
├── packaging/                  # Windows (PyInstaller), Linux, Flatpak
└── resources/                  # Ícones
```

## Ambiente Oficial de Desenvolvimento

Para evitar divergências de Python e virtualenv entre ambientes, o EraserID utiliza um fluxo padronizado:

| Componente | Ambiente |
|------------|----------|
| **Editor** | VS Code (BigLinux) |
| **Execução** | Ubuntu via distrobox |

### Como usar

1. Abra o projeto no VS Code (BigLinux)
2. Execute o script `run-dev.sh` no terminal para iniciar a aplicação:
   ```bash
   ./run-dev.sh
   ```

Ou execute manualmente pelo terminal Ubuntu (distrobox):
```bash
distrobox enter Ubuntu
cd /home/vanessa/Projetos/EraserID
source .venv/bin/activate
python main.py
```

### Por que este fluxo?

- O Ubuntu (distrobox) fornece Python 3.12 estável
- Evita conflitos entre o Python do sistema BigLinux (Manjaro) e o projeto
- Garante que todas as dependências estejam instaladas no ambiente correto
- A virtualenv tem um único responsável (Ubuntu distrobox)

## Requisitos

Programas do sistema, usados no computador (nada vai para a nuvem):

| Programa | Para quê | BigLinux/Manjaro | Ubuntu (inclusive o distrobox do `run-dev.sh`) | Windows |
|----------|----------|------------------|------------------------------------------------|---------|
| Tesseract + português | PDFs digitalizados | `sudo pacman -S tesseract tesseract-data-por` | `sudo apt install tesseract-ocr tesseract-ocr-por` | instalador "Tesseract at UB Mannheim", com o idioma Portuguese |
| LibreOffice | ODT, DOC, DOTX, RTF | `sudo pacman -S libreoffice-still` | `sudo apt install libreoffice-writer` | instalador do site do LibreOffice |

O `run-dev.sh` roda dentro do Ubuntu do distrobox: os programas instalados no
BigLinux não aparecem lá dentro, então instale-os também no distrobox.

Bibliotecas Python (`requirements.txt`):

- Python 3.12+ (via Ubuntu distrobox)
- PySide6
- PyMuPDF (fitz)
- markitdown
- PyYAML
- beautifulsoup4
- spaCy + pt_core_news_sm

## Build Automático

O EraserID utiliza GitHub Actions para gerar executáveis Windows automaticamente.

### Como baixar o executável

1. Acesse a aba [Actions](https://github.com/Vangl-dev/EraserID/actions) do repositório
2. Clique no build mais recente da workflow "Build Windows"
3. Na seção "Artifacts", baixe o arquivo `EraserID-Windows-<versão>.zip`
4. Extraia e execute `EraserID.exe`

### Trigger automático

Os builds são executados automaticamente em:
- Push para `master` ou `main`
- Pull requests para `master` ou `main`
- Build manual via `workflow_dispatch`

### Estrutura do pipeline

```
.github/workflows/
└── build-windows.yml    # Build Windows via PyInstaller
```

### Reutilização

O pipeline é reutilizável para outros apps da suíte VanglDev (LexProof, Cantai, LexSentinel). Para reutilizar:

1. Copie `.github/workflows/build-windows.yml`
2. Crie `app_info.py` com `APP_NAME` e `APP_VERSION`
3. Crie `packaging/windows/<app>.spec`
4. O pipeline detecta automaticamente o nome e versão do app

## Contribuindo

1. Faça um fork do repositório
2. Crie uma branch para sua alteração (`git checkout -b feature/nova-feature`)
3. Faça commit das alterações (`git commit -m 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## Licença

MIT
