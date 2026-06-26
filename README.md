# EraserID


![EraserID](resources/screenshots/main-window.png)

Ferramenta desktop para conversão e anonimização documental voltada à preparação de arquivos para IA, RAG e compartilhamento seguro.


## Recursos

* Interface gráfica em PySide6
* Processamento individual ou em lote
* Conversão automática para Markdown
* Integração com tema nativo Qt/KDE

## Formatos suportados

* PDF
* DOCX
* ODT
* TXT
* HTML

## Anonimização

Atualmente são detectados e substituídos:

* CPF
* CNPJ
* E-mail
* Telefone
* Número de processo CNJ

## Saídas

O usuário pode escolher gerar:

* Markdown original
* Markdown anonimizado
* YAML opcional com mapeamento das substituições

## Exemplo

Entrada:

```text
Processo 1001234-56.2025.8.26.0100

CPF 123.456.789-00

Email pessoa@exemplo.com
```

Saída:

```text
Processo [PROCESSO_001]

CPF [CPF_001]

Email [EMAIL_001]
```

## Ambiente de Desenvolvimento

O projeto utiliza ambiente virtual Python (.venv). O diretório `.venv` não deve ser versionado.

Caso o Python do sistema seja atualizado (ex.: 3.12 → 3.14), a virtualenv deve ser recriada:

```bash
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Executando o projeto

```bash
./run.sh
```

Ou manualmente:

```bash
source .venv/bin/activate
python main.py
```

## Licença

MIT
