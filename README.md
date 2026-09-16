# EraserID

![EraserID](resources/screenshots/main-window.png)

Ferramenta desktop para conversão e anonimização documental voltada à preparação de arquivos para IA, RAG e compartilhamento seguro.

## Conversão MinerU

A interface usa a pipeline oficial `MinerU → normalização → anonimização → validação → exportação`. Configure a API criando `.env` a partir de `.env.example`; nunca inclua a chave no código ou no Git. Sem `MINERU_API_KEY`, o aplicativo utiliza a Agent API, sujeita a limites por IP.

Para PDFs, OCR em português é habilitado. PDFs com mais de 20 páginas são agrupados em faixas de progresso, mas preservam um marcador `<!-- PAGE:N -->` por página. Por padrão, os arquivos `documento.md`, `documento_anon.md` e `documento_validation.json` são salvos ao lado do documento de origem; a pasta de saída pode ser escolhida na interface.

## Funcionalidades

- Conversão automática para Markdown
- Anonimização híbrida (Regex + spaCy NER + LegalContextRecognizer)
- Detecção de: CPF, CNPJ, e-mail, telefone, processo, RG, OAB, placas, nomes, endereços, empresas
- LegalContextRecognizer: 19 padrões jurídicos (Sr., Dr., Autor, Réu, etc.)
- QualityEvaluator: métricas de qualidade automáticas
- ValidationEngine: parecer de segurança para envio a IA
- Processamento individual ou em lote
- Drag & Drop nativo
- Cópia direta para área de transferência
- Interface desktop com tema nativo Qt/KDE
- Persistência de configurações
- Conversão MinerU com OCR em português e processamento assíncrono

## Formatos suportados

| Formato | Entrada |
|---------|---------|
| PDF, DOCX e imagem suportada pelo MinerU | Sim |

## Saídas geradas

- Markdown original
- Markdown anonimizado
- YAML com mapeamento das substituições
- quality.json (métricas de qualidade)
- validation.json (parecer de segurança)

## Anonimização

O EraserID utiliza um sistema de anonimização híbrida:

### Regex (padrões)
- CPF, CNPJ, RG, OAB
- E-mail, Telefone
- Processo judicial
- Placas de veículo
- NIT, PIS, CNH
- Endereço IP

### spaCy NER (reconhecimento de entidades)
- Nomes de pessoas
- Empresas e organizações
- Endereços e localidades
- Cidades e estados

### LegalContextRecognizer (regras jurídicas)
- Títulos de tratamento (Sr., Sra., Dr., Dra.)
- Partes processuais (Autor, Réu, Reclamante)
- Inventário (Inventariante, Outorgante)
- Testemunhas e depoentes
- Advogados e magistrados

### Validação de Segurança

O ValidationEngine classifica o documento em 4 níveis:

| Nível | Score | Significado |
|-------|-------|-------------|
| VERDE | 90-100 | Documento aparentemente seguro |
| AMARELO | 70-89 | Pequenas entidades remanescentes |
| LARANJA | 50-69 | Diversas entidades sensíveis |
| VERMELHO | 0-49 | NÃO recomendado para envio |

### Vantagens
- Funciona 100% offline
- Modelo de linguagem local (~13MB)
- Compatível com BigLinux e Windows
- Não depende de internet ou APIs externas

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

# Converter um ou mais arquivos para Markdown (padrão: anonimiza)
python cli.py documento.pdf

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
├── run.sh                      # Script de execução
├── run-dev.sh                  # Script de dev (distrobox)
├── requirements.txt            # Dependências
├── src/                        # Núcleo da aplicação
│   ├── core/                   # Interfaces e modelos (puro)
│   │   ├── interfaces/         # Protocols (Connector, Exporter, Workflow)
│   │   ├── models/             # Dataclasses (DocumentResult, AnonymizationState)
│   │   ├── capabilities.py     # Capability Flag enum
│   │   └── document_validator.py
│   ├── engines/                # Motores de conversão
│   │   ├── base.py             # ConversionEngine (interface)
│   │   ├── pymupdf_engine.py   # Motor PDF
│   │   ├── markitdown_engine.py # Motor DOCX/ODT/TXT/HTML
│   │   ├── docling_engine.py   # Motor avançado (experimental)
│   │   ├── mineru_engine.py    # Motor MinerU (oficial)
│   │   └── ocr_engine.py       # Placeholder
│   ├── document_pipeline/      # Pipeline oficial
│   │   ├── normalize.py        # Normalização de Markdown
│   │   ├── anonymize.py        # Anonimização de dados sensíveis
│   │   └── validate.py         # Validação pós-anonimização
│   ├── connectors/             # Conexões com fontes de processamento
│   │   ├── local/              # PyMuPDF, MarkItDown, Regex, spaCy
│   │   └── remote/             # Futuro
│   ├── adapters/               # Normalização de resultados
│   ├── exporters/              # Geração de saída (Markdown, YAML)
│   ├── workflows/              # Sequências de etapas
│   ├── registries/             # Catálogos de implementações
│   ├── resolver/               # Resolução baseada em capabilities
│   ├── policies/               # Regras de processamento
│   ├── services/               # Orquestração (PipelineEngine, EventBus)
│   ├── benchmark/              # Framework de benchmark
│   └── config/                 # Configuração centralizada
├── ui/                         # Interface gráfica (MVVM)
│   ├── app.py                  # Bootstrap
│   ├── main_window.py          # Router entre views
│   ├── progress_window.py      # Janela de progresso (Dolphin)
│   ├── views/                  # Telas
│   ├── viewmodels/             # Estado + lógica de apresentação
│   ├── widgets/                # Componentes atômicos
│   └── design_system/          # Tokens visuais
├── tests/                      # Testes
│   ├── unit/                   # Testes unitários
│   ├── integration/            # Testes de integração
│   └── fixtures/               # Dados de teste
├── docs/                       # Documentação
├── scripts/                    # Scripts utilitários
│   ├── eraserid-launcher.sh    # Launcher para Dolphin Service Menu
│   ├── run_benchmark.py        # Executa benchmark
│   └── generate_pdfs.py        # Gera PDFs de teste
├── packaging/                  # Empacotamento
│   ├── windows/                # PyInstaller
│   ├── linux/                  # Atalho, instalação e Service Menu
│   └── flatpak/                # Flatpak
├── experiments/                # Provas de conceito
└── resources/                  # Ícones e assets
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
