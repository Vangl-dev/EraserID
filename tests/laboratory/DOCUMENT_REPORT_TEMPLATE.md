# Template de Relatório por Documento
# Laboratório de Casos Reais — EraserID

<!-- Preencha para cada documento testado -->

## Documento: {document_id}

### Metadados

| Campo | Valor |
|-------|-------|
| Arquivo | {filename} |
| Categoria | {category} |
| Origem | {source} |
| Tipo | {type} |
| Páginas | {pages} |
| Possui Tabelas | {has_tables} |
| Multi-coluna | {has_multi_columns} |
| PDF Digital | {is_digital_pdf} |
| PDF Escaneado | {is_scanned_pdf} |

### Resultado por Engine

#### {engine_name}

| Métrica | Valor |
|---------|-------|
| Sucesso | {success} |
| Tempo (s) | {processing_time} |
| Caracteres | {characters} |
| Palavras | {words} |
| Linhas | {lines} |
| Tabelas Detectadas | {tables_detected} |
| Títulos Encontrados | {titles_found} |
| Processos CNJ | {processos_found} |
| CPFs | {cpfs_found} |
| CNPJs | {cnpjs_found} |

### Problemas Encontrados

<!-- Lista de problemas identificados na conversão -->

| ID | Categoria | Descrição | Severidade |
|----|-----------|-----------|------------|
| PROB-001 | {category} | {description} | {severity} |

### Causa Provável

<!-- Análise da causa raiz do problema -->

### Possível Solução

<!-- Hipótese de solução (sem implementar) -->

### Necessidade de Novo Engine

<!-- O engine atual é capaz de resolver? Sim/Não/Parcialmente -->
