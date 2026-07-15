# EraserID

![EraserID](resources/screenshots/main-window.png)

Ferramenta desktop para conversão e anonimização documental voltada à preparação de arquivos para IA, RAG e compartilhamento seguro.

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
- Funciona 100% offline

## Formatos suportados

| Formato | Entrada |
|---------|---------|
| PDF     | Sim     |
| DOCX    | Sim     |
| ODT     | Sim     |
| TXT     | Sim     |
| HTML    | Sim     |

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

## Estrutura do projeto

```
EraserID/
├── main.py                     # Ponto de entrada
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
│   │   ├── mineru_engine.py    # Placeholder
│   │   └── ocr_engine.py       # Placeholder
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
│   ├── views/                  # Telas
│   ├── viewmodels/             # Estado + lógica de apresentação
│   ├── widgets/                # Componentes atômicos
│   ├── design_system/          # Tokens visuais
│   └── resources/              # Assets
├── tests/                      # Testes
│   ├── unit/                   # 154 testes unitários
│   ├── integration/            # 8 testes de integração
│   └── fixtures/               # Dados de teste (PDFs jurídicos)
├── docs/                       # Documentação
├── scripts/                    # Scripts utilitários
│   ├── run_benchmark.py        # Executa benchmark
│   └── generate_pdfs.py        # Gera PDFs de teste
├── packaging/                  # Empacotamento
│   ├── windows/                # PyInstaller
│   ├── linux/                  # Atalho e instalação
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
