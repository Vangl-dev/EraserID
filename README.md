# EraserID

![EraserID](resources/screenshots/main-window.png)

Ferramenta desktop para conversão e anonimização documental voltada à preparação de arquivos para IA, RAG e compartilhamento seguro.

## Funcionalidades

- Conversão automática para Markdown
- Anonimização de dados sensíveis (CPF, CNPJ, e-mail, telefone, processo)
- Processamento individual ou em lote
- Drag & Drop nativo
- Cópia direta para área de transferência
- Interface desktop com tema nativo Qt/KDE
- Persistência de configurações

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

### Flatpak

Em preparação.

## Estrutura do projeto

```
EraserID/
├── main.py                 # Ponto de entrada
├── app_info.py             # Metadados e versão
├── run.sh                  # Script de execução
├── requirements.txt        # Dependências
├── ui/
│   ├── main_window.py      # Janela principal
│   ├── components.py       # Widgets reutilizáveis
│   ├── design_system.py    # Tokens de design
│   └── workers.py          # Processamento em background
├── converters/
│   └── converter.py        # Conversão de formatos
├── processors/
│   └── processor.py        # Pipeline de processamento
├── anonymizer/
│   ├── anonymizer.py       # Lógica de anonimização
│   └── patterns.py         # Regex para detecção
├── exporters/
│   └── yaml_export.py      # Exportação YAML
├── resources/
│   ├── icon.png
│   └── icon256.png
└── packaging/
    ├── windows/            # PyInstaller
    ├── flatpak/            # Flatpak
    └── linux/              # Atalho e instalação
```

## Requisitos

- Python 3.10+
- PySide6
- PyMuPDF (fitz)
- markitdown
- PyYAML
- beautifulsoup4

## Contribuindo

1. Faça um fork do repositório
2. Crie uma branch para sua alteração (`git checkout -b feature/nova-feature`)
3. Faça commit das alterações (`git commit -m 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## Licença

MIT
