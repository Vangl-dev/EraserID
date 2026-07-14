# Arquitetura de Motores de Conversão

**Data:** 2026-07-14
**Versão:** 2.0.0
**Status:** Docling integrado experimentalmente

---

## Visão Geral

O EraserID utiliza uma arquitetura baseada em **motores de conversão** (`ConversionEngine`) para extrair texto de documentos e produzir Markdown. Cada motor encapsula uma dependência tecnológica específica e pode ser substituído sem alterar o restante da aplicação.

---

## Fluxo da Pipeline

### Fluxo Anterior (Inconsistente)

```
Documento → Engine → Exportadores
              ↑
         Nunca passa por Regex/spaCy
```

### Fluxo Atual (Unificado)

```
Documento
    ↓
Conversão (PyMuPDF / MarkItDown)
    ↓
Regex (CPF, CNPJ, Email, etc.)
    ↓
spaCy (Nomes, Empresas, Locais)
    ↓
Estado da Anonimização
    ↓
Exportadores (MD, MD_anon, YAML)
```

### Regra Fundamental

**Toda exportação anonimizada passa obrigatoriamente pela etapa de anonimização.**

O pipeline nunca gera `_anon.md` sem antes executar Regex + spaCy.

---

## Componentes

### AnonymizationState (Enum)

Localização: `src/core/models/document.py`

```python
class AnonymizationState(Enum):
    NOT_REQUESTED = auto()      # Anonimização não solicitada
    PROCESSED_NO_CHANGES = auto()  # Processada, sem entidades encontradas
    PROCESSED_WITH_CHANGES = auto()  # Processada, entidades substituídas
    FAILED = auto()            # Falha no processamento
```

### DocumentResult (Modelo)

Localização: `src/core/models/document.py`

```python
@dataclass(frozen=True)
class DocumentResult:
    original_path: Path
    content: str
    metadata: dict[str, Any]
    anonymization_state: AnonymizationState
    mapping: dict[str, str] | None
    metrics: ConversionMetrics | None

    @property
    def anonymized(self) -> bool:
        return self.anonymization_state == AnonymizationState.PROCESSED_WITH_CHANGES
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

**Responsabilidades:**
- Orquestrar conversão + anonimização em sequência
- Resolver connectors via CapabilityResolver
- Gerenciar ciclo de vida (connect/disconnect)
- Emitir eventos para UI

### Exporters (Simples)

Os exportadores agora são simples:
- Recebem `DocumentResult` com conteúdo já processado
- Não decidem se documento foi anonimizado
- Apenas salvam o conteúdo fornecido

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

O pipeline automaticamente usará o novo motor para conversão.

---

## Decisões de Design

### DECISION-015: Pipeline Unificada

**Status:** Aceita
**Data:** 2026-07-14

**Contexto:**
O pipeline anterior permitia gerar `_anon.md` sem executar anonimização.

**Decisão:**
Unificar conversão e anonimização em sequência dentro do PipelineEngine.

**Consequências:**
- Toda exportação anonimizada passa por Regex + spaCy
- Exportadores são simplificados (apenas salvam)
- Estado explícito via AnonymizationState

### DECISION-016: AnonymizationState Enum

**Status:** Aceita
**Data:** 2026-07-14

**Contexto:**
O booleano `anonymized` era ambíguo.

**Decisão:**
Substituir por enum com 4 estados explícitos.

**Consequências:**
- Sem ambiguidade sobre estado da anonimização
- Código mais legível e manutenível

---

**Última atualização:** 2026-07-14

---

## Componentes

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

### EngineRegistry (Catálogo)

Localização: `src/registries/engine_registry.py`

```python
class EngineRegistry:
    def register(self, name: str, engine: ConversionEngine) -> None: ...
    def get(self, name: str) -> ConversionEngine: ...
    def list_all(self) -> dict[str, ConversionEngine]: ...
    def find_for_file(self, file_path: Path) -> list[ConversionEngine]: ...
    def list_formats(self) -> dict[str, set[str]]: ...
```

**Responsabilidades:**
- Armazenar e listar motores disponíveis
- Encontrar motores por arquivo
- Listar formatos suportados

---

## Motores Implementados

| Motor | Formatos | Biblioteca | Status |
|-------|----------|------------|--------|
| `PyMuPDFEngine` | .pdf | PyMuPDF (fitz) | ✅ Implementado |
| `MarkItDownEngine` | .docx, .odt, .txt, .html | markitdown | ✅ Implementado |
| `MinerUEngine` | .pdf | MinerU | ⏳ Placeholder |
| `OCREngine` | .pdf, .png, .jpg | Tesseract | ⏳ Placeholder |

---

## Fluxo de Conversão

```
Arquivo de entrada
       │
       ▼
EngineRegistry.find_for_file()
       │
       ▼
ConversionEngine.convert()
       │
       ▼
DocumentResult (content=Markdown)
```

---

## Como Adicionar um Novo Motor

### 1. Criar o arquivo do motor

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
        return {".pdf", ".ext"}

    def convert(self, file_path: Path) -> DocumentResult:
        # Lógica de conversão
        content = "..."
        return DocumentResult(
            original_path=file_path,
            content=content,
            metadata={"engine": self.name},
        )

    def can_convert(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_formats
```

### 2. Registrar no `EngineRegistry`

```python
# Em ui/app.py ou módulo de bootstrap

from src.engines.novo_engine import NovoEngine

engine_registry = EngineRegistry()
engine_registry.register("novo", NovoEngine())
```

### 3. Adicionar testes

```python
# tests/unit/test_novo_engine.py

from src.engines.novo_engine import NovoEngine


class TestNovoEngine:
    def test_name(self):
        engine = NovoEngine()
        assert engine.name == "NovoMotor"

    def test_supported_formats(self):
        engine = NovoEngine()
        assert ".pdf" in engine.supported_formats

    def test_can_convert(self):
        engine = NovoEngine()
        assert engine.can_convert(Path("test.pdf")) is True
```

---

## Relação com Connectors

A arquitetura atual possui duas abstrações complementares:

| Abstração | Escopo | Uso |
|-----------|--------|-----|
| `Connector` | Qualquer fonte de processamento | Pipeline, Anonimização, OCR |
| `ConversionEngine` | Especificamente conversão → Markdown | Motores de extração |

**Connector** é mais amplo — inclui anonimização (`RegexConnector`, `SpacyConnector`).
**ConversionEngine** é específico — foca em extrair texto e produzir Markdown.

Os motores implementam **ambas** as interfaces quando necessário, permitindo:
- Uso via `EngineRegistry` para workflows de conversão
- Uso via `ConnectorRegistry` para pipelines que misturam conversão e anonimização

---

## Decisões de Design

### DECISION-015: ConversionEngine como Interface Separada

**Status:** Aceita
**Data:** 2026-07-14

**Contexto:**
O `Connector` genérico serve para múltiplos propósitos (conversão, anonimização, OCR). Motores de conversão precisam de uma interface mais específica.

**Decisão:**
Criar `ConversionEngine` como interface dedicada a conversão de documentos para Markdown.

**Consequências:**
- Separação clara de responsabilidades
- Interface mais enxuta para motores
- Possibilidade de especialização futura
- Compatibilidade com `Connector` existente

---

**Última atualização:** 2026-07-14
