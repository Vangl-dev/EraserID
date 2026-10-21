# Arquitetura de Motores de Conversão

**Data:** 2026-07-14
**Versão:** 2.0.0
**Status:** Docling integrado experimentalmente

---

## Visão Geral

O EraserID utiliza uma arquitetura baseada em **motores de conversão** (`ConversionEngine`) para extrair texto de documentos e produzir Markdown. Cada motor encapsula uma dependência tecnológica específica e pode ser substituído sem alterar o restante da aplicação.

---

## Fluxo da Pipeline

```
Documento
    ↓
Conversão (PyMuPDF / MarkItDown / Docling)
    ↓
Regex (CPF, CNPJ, Email, etc.)
    ↓
spaCy (Nomes, Empresas, Locais)
    ↓
Validação (DocumentValidator)
    ↓
Exportadores (MD, MD_anon, YAML)
```

### Regra Fundamental

**Toda exportação anonimizada passa obrigatoriamente pela etapa de anonimização.**

O pipeline nunca gera `_anon.md` sem antes executar Regex + spaCy.

---

## Componentes Principais

### ConversionEngine (Interface)

Localização: `src/engines/base.py`

```python
class ConversionEngine(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def supported_formats(self) -> set[str]: ...

    def convert(self, file_path: Path) -> DocumentResult: ...

    def can_convert(self, file_path: Path) -> bool: ...
```

**Responsabilidades:**
- Definir o contrato público para motores de conversão
- Especificar formatos suportados
- Produzir `DocumentResult` com conteúdo Markdown

### AnonymizationState (Enum)

Localização: `src/core/models/document.py`

```python
class AnonymizationState(Enum):
    NOT_REQUESTED = auto()
    PROCESSED_NO_CHANGES = auto()
    PROCESSED_WITH_CHANGES = auto()
    FAILED = auto()
```

### PipelineEngine (Orquestrador)

Localização: `src/services/pipeline_engine.py`

```python
class PipelineEngine:
    def execute(self, workflow, file_path, config) -> DocumentResult:
        # 1. Conversão
        result = self._run_conversion(file_path)

        # 2. Anonimização (se solicitada)
        if config["exports"].get("anonymized", False):
            result = self._run_anonymization(result)

        # 3. Exportação
        self._export(result, config)

        return result
```

---

## Motores Implementados

| Motor | Formatos | Biblioteca | Status | Velocidade |
|-------|----------|------------|--------|------------|
| `PyMuPDFEngine` | .pdf | PyMuPDF (fitz) | ✅ Principal | 0.032s |
| `MarkItDownEngine` | .docx, .odt, .txt, .html | markitdown | ✅ Office | - |
| `DoclingEngine` | .pdf, .docx, .html, .epub | docling | ✅ Opcional | 9.379s |
| `MinerUEngine` | .pdf | MinerU | ⏳ Placeholder | - |
| `OCREngine` | .pdf, .png, .jpg | Tesseract | ⏳ Placeholder | - |

---

## Como Adicionar um Novo Motor

### 1. Criar o engine

```python
# src/engines/novo_engine.py
from pathlib import Path
from src.core.models.document import DocumentResult

class NovoEngine:
    @property
    def name(self) -> str:
        return "NovoMotor"

    @property
    def supported_formats(self) -> set[str]:
        return {".pdf"}

    def convert(self, file_path: Path) -> DocumentResult:
        content = "..."
        return DocumentResult(
            original_path=file_path,
            content=content,
            metadata={"engine": self.name},
        )

    def can_convert(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_formats
```

### 2. Registrar como connector

```python
# Em ui/app.py
connector_registry.register("novo", NovoEngine())
```

### 3. Participar do benchmark

O engine participa automaticamente do benchmark quando registrado.

---

## Decisões de Design

### DECISION-015: Pipeline Unificada

**Status:** Aceita
**Data:** 2026-07-14

**Contexto:** O pipeline anterior permitia gerar `_anon.md` sem executar anonimização.

**Decisão:** Unificar conversão e anonimização em sequência dentro do PipelineEngine.

**Consequências:**
- Toda exportação anonimizada passa por Regex + spaCy
- Exportadores são simplificados (apenas salvam)
- Estado explícito via AnonymizationState

### DECISION-016: AnonymizationState Enum

**Status:** Aceita
**Data:** 2026-07-14

**Contexto:** O booleano `anonymized` era ambíguo.

**Decisão:** Substituir por enum com 4 estados explícitos.

**Consequências:**
- Sem ambiguidade sobre estado da anonimização
- Código mais legível e manutenível

### DECISION-017: Docling como Engine Opcional

**Status:** Aceita
**Data:** 2026-07-14

**Contexto:** Necessidade de engine avançado para documentos complexos.

**Decisão:** Integrar Docling como engine opcional, mantendo PyMuPDF como principal.

**Consequências:**
- PyMuPDF permanece para velocidade (293x mais rápido)
- Docling disponível para documentos que precisam de mais caracteres
- Benchmark automatizado compara automaticamente

---

## Benchmark

O benchmark é executado automaticamente via `scripts/run_benchmark.py`.

### Métricas Coletadas

- Tempo de processamento
- Caracteres extraídos
- Palavras
- Linhas
- Páginas detectadas
- Títulos encontrados
- Tabelas detectadas
- Links preservados
- Imagens detectadas
- **Métricas jurídicas:** Processos, CPFs, CNPJs, Artigos, Datas, Valores

### Resultados Atuais

| Engine | Tempo | Caracteres | Processos | CPFs | CNPJs |
|--------|-------|------------|-----------|------|-------|
| PyMuPDF | 0.032s | 6,380 | 3 | 5 | 7 |
| Docling | 9.379s | 6,599 | 3 | 5 | 7 |

---

**Última atualização:** 2026-07-14
