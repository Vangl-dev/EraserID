# Diagnóstico — Bug Crítico: Processamento sem Gerar Arquivos

**Data:** 2026-07-09
**Responsável:** Vanessa GLdev
**Status:** Causa raiz identificada

---

## Sintoma

- O processamento termina normalmente
- A tabela mostra "✔ Concluído"
- As estatísticas contabilizam 1 Markdown
- **Nenhum arquivo Markdown é criado**
- A pasta de saída permanece vazia
- O botão "Copiar Markdown" não possui conteúdo

---

## Investigação

### 1. O Markdown realmente foi gerado?

**RESPOSTA: NÃO**

O Markdown é gerado em memória (`result.content`), mas nunca é salvo em disco.

### 2. O texto existe em memória?

**RESPOSTA: SIM**

`result.content` contém o texto extraído (203 caracteres no teste).

### 3. O método responsável por salvar o arquivo é chamado?

**RESPOSTA: NÃO**

O método `exporter.export()` nunca é chamado porque o loop não encontra exports.

### 4. Causa Raiz

**Arquivo:** `ui/main_window.py` (linhas 294-300)

**Código atual:**
```python
config = {
    "workflow": "conversion",
    "export_markdown": self.chk_md.isChecked(),
    "export_anonymized": self.chk_anon.isChecked(),
    "export_yaml": self.chk_yaml.isChecked(),
    "output_path": self.pasta_saida,
}
```

**Código esperado pelo PipelineEngine:**
```python
config = {
    "workflow": "conversion",
    "exports": {
        "markdown": True,
        "anonymized": True,
        "yaml": True,
    },
    "output_path": self.pasta_saida,
}
```

### 5. Verificação no PipelineEngine

**Arquivo:** `src/services/pipeline_engine.py` (linha 51)

```python
for format_name, should_export in config.get("exports", {}).items():
```

`config.get("exports", {})` retorna `{}` porque a chave `"exports"` não existe.

O loop nunca executa. Nenhum exportador é chamado.

---

## Resultado do Teste

### Config Incorreta (atual)

```
Config: {'workflow': 'conversion', 'export_markdown': True, ...}
exports key: {}
Files created: []
```

### Config Correta

```
Config: {'workflow': 'conversion', 'exports': {'markdown': True}, ...}
Files created: [sample.md]
```

---

## Conclusão

### Caminho completo onde tentou salvar

`/tmp/test_output/sample.md` (ou `self.pasta_saida`)

### Se o arquivo foi realmente criado

**NÃO** - com a config atual

### Tamanho do conteúdo em caracteres

203 caracteres (em memória)

### Motivo exato

**Incompatibilidade de formato de configuração:**

- `main_window.py` passa: `export_markdown: True`
- `pipeline_engine.py` espera: `exports: {markdown: True}`

O `PipelineEngine.execute()` nunca encontra a chave `"exports"` no config, então o loop de exportação nunca executa.

---

## Correção Necessária

Atualizar `main_window.py` para usar o formato correto de configuração:

```python
config = {
    "workflow": "conversion",
    "exports": {
        "markdown": self.chk_md.isChecked(),
        "anonymized": self.chk_anon.isChecked(),
        "yaml": self.chk_yaml.isChecked(),
    },
    "output_path": self.pasta_saida,
}
```

Isso deve ser feito em:
- `_iniciar_worker_arquivo()`
- `_iniciar_worker_pasta()`
- `_iniciar_worker_lote()`

---

**Última atualização:** 2026-07-09
