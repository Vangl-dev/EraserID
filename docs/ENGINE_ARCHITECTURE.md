# Arquitetura de Motores de Conversão

**Data:** 2026-07-14
**Versão:** 1.1.0
**Status:** Infraestrutura criada

---

## Visão Geral

O EraserID utiliza uma arquitetura baseada em **motores de conversão** (`ConversionEngine`) para extrair texto de documentos e produzir Markdown. Cada motor encapsula uma dependência tecnológica específica e pode ser substituído sem alterar o restante da aplicação.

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
