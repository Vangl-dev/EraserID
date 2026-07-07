# ARCHITECTURE

## Visão Geral

EraserID é uma plataforma de processamento documental desktop, construída com Python + PySide6. Converte documentos (PDF, DOCX, ODT, TXT, HTML) para Markdown, aplica anonimização de dados sensíveis e gera mapeamentos YAML. Arquitetura projetada para crescer como plataforma extensível.

## Arquitetura Atual ( Pré-Migração)

```
EraserID/
├── main.py                 # Ponto de entrada
├── app_info.py             # Metadados (versão, nome)
├── ui/
│   ├── main_window.py      # Janela principal (544 linhas)
│   ├── components.py       # Widgets reutilizáveis (312 linhas)
│   ├── design_system.py    # Tokens de design (45 linhas)
│   └── workers.py          # QThread workers (190 linhas)
├── converters/
│   └── converter.py        # Conversão PDF/markdown (96 linhas)
├── processors/
│   └── processor.py        # Pipeline de processamento (51 linhas)
├── anonymizer/
│   ├── anonymizer.py       # Lógica de anonimização (41 linhas)
│   └── patterns.py         # Regex para detecção (20 linhas)
├── exporters/
│   └── yaml_export.py      # Exportação YAML (42 linhas)
├── resources/
│   └── __init__.py         # Resolver path de recursos
└── packaging/              # Empacotamento (Windows, Flatpak, Linux)
```

## Arquitetura Final ( Pós-Migração)

```
EraserID/
├── src/
│   ├── core/                       # Puro: sem dependências externas
│   │   ├── interfaces/             # Protocols
│   │   │   ├── connector.py        # O que um connector faz
│   │   │   ├── exporter.py         # O que um exporter faz
│   │   │   ├── workflow.py         # O que um workflow faz
│   │   │   └── pipeline.py         # O que o pipeline engine faz
│   │   ├── models/                 # Dataclasses imutáveis
│   │   │   ├── document.py         # DocumentResult
│   │   │   └── mapping.py          # AnonymizationMapping
│   │   └── capabilities.py        # Capability Flag enum
│   │
│   ├── connectors/                 # Conexões com fontes de processamento
│   │   ├── local/
│   │   │   ├── pymupdf_connector.py
│   │   │   ├── markitdown_connector.py
│   │   │   └── regex_connector.py
│   │   └── remote/                 # Futuro
│   │       └── mistral_connector.py
│   │
│   ├── adapters/                   # Normalização de resultados
│   │   ├── pdf_adapter.py
│   │   ├── markdown_adapter.py
│   │   └── anonymization_adapter.py
│   │
│   ├── exporters/                  # Geração de saída
│   │   ├── markdown_exporter.py
│   │   └── yaml_exporter.py
│   │
│   ├── workflows/                  # Sequências de etapas
│   │   ├── base.py                 # WorkflowStep protocol
│   │   ├── conversion.py
│   │   ├── anonymization.py
│   │   ├── ocr.py
│   │   └── external_service.py
│   │
│   ├── registries/                 # Catálogos de implementações
│   │   ├── connector_registry.py
│   │   ├── workflow_registry.py
│   │   └── exporter_registry.py
│   │
│   ├── resolver/                   # Resolução baseada em capabilities
│   │   ├── capability_resolver.py
│   │   └── policy_engine.py
│   │
│   ├── policies/                   # Regras de processamento
│   │   ├── base.py                 # Policy protocol
│   │   ├── local_preference.py
│   │   ├── remote_prohibition.py
│   │   ├── confirmation_required.py
│   │   └── policy_registry.py
│   │
│   ├── services/                   # Orquestração
│   │   ├── pipeline_engine.py      # Executa workflows
│   │   ├── processing_service.py   # Service layer
│   │   └── event_bus.py            # Notificações (comunicação apenas)
│   │
│   └── config/
│       └── settings.py
│
├── ui/                             # Apresentação (MVVM)
│   ├── app.py                      # Bootstrap
│   ├── main_window.py              # Router entre views
│   ├── views/                      # Telas
│   │   ├── home_view.py
│   │   ├── processing_view.py
│   │   └── results_view.py
│   ├── viewmodels/                 # Estado + lógica de apresentação
│   │   ├── home_viewmodel.py
│   │   ├── processing_viewmodel.py
│   │   └── results_viewmodel.py
│   ├── dialogs/                    # Diálogos modais
│   │   ├── about_dialog.py
│   │   └── error_dialog.py
│   ├── widgets/                    # Componentes atômicos
│   │   ├── drop_area.py
│   │   ├── card_widget.py
│   │   ├── buttons.py
│   │   ├── status_bar.py
│   │   ├── stats_widget.py
│   │   ├── queue_widget.py
│   │   ├── details_widget.py
│   │   └── progress_widget.py
│   ├── design_system/              # Tokens visuais
│   │   ├── colors.py
│   │   ├── typography.py
│   │   ├── spacing.py
│   │   └── theme.py
│   └── resources/                  # Assets
│       ├── icons/
│       └── resource_path.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
├── docs/
├── packaging/
├── main.py
├── app_info.py
└── (demais arquivos raiz)
```

---

## Visão Geral das Camadas

```
┌──────────────────────────────────────────────────────────┐
│                       UI Layer                            │
│  views/ ← viewmodels/ ← widgets/ ← design_system/        │
│                                                          │
│  Padrão: MVVM (signals/slots como bindings)              │
│  Regra: Zero lógica de negócio                           │
└──────────────────────┬───────────────────────────────────┘
                       │ (chama services via interfaces)
┌──────────────────────▼───────────────────────────────────┐
│                   Service Layer                           │
│  processing_service.py                                    │
│  pipeline_engine.py                                       │
│  event_bus.py (comunicação apenas)                        │
│                                                          │
│  Orquestra workflows, conecta capabilities a connectors   │
└──────────────────────┬───────────────────────────────────┘
                       │ (usa resolver + policies)
┌──────────────────────▼───────────────────────────────────┐
│                Resolution Layer                           │
│  capability_resolver.py  ←  policy_engine.py              │
│                                                          │
│  Resolve QUAL connector usar com base em:                 │
│  1. Capabilities solicitadas pelo workflow                │
│  2. Policies configuradas pelo usuário/sistema            │
└──────────────────────┬───────────────────────────────────┘
                       │ (seleciona connector)
┌──────────────────────▼───────────────────────────────────┐
│                  Workflow Layer                            │
│  workflows/ ← registries/                                 │
│                                                          │
│  Define sequências de etapas declarativamente             │
│  Declara capabilities requeridas                          │
└──────────────────────┬───────────────────────────────────┘
                       │ (usa connectors, adapters, exporters)
┌──────────────────────▼───────────────────────────────────┐
│              Implementation Layer                          │
│  connectors/    adapters/    exporters/                    │
│  (conecta)     (normaliza)  (gera saída)                  │
└──────────────────────┬───────────────────────────────────┘
                       │ (implementa interfaces)
┌──────────────────────▼───────────────────────────────────┐
│                    Core Layer                              │
│  interfaces/  ←  models/  ←  capabilities.py              │
│  (define o quê)  (dados)    (o que é possível)            │
└──────────────────────────────────────────────────────────┘
```

---

## Core Layer

### Interfaces (Protocols)

```python
# src/core/interfaces/connector.py
from typing import Protocol
from pathlib import Path
from src.core.models.document import DocumentResult
from src.core.capabilities import Capability

class Connector(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def capabilities(self) -> set[Capability]: ...

    def connect(self) -> bool: ...

    def process(self, file_path: Path, **kwargs) -> DocumentResult: ...

    def can_process(self, file_path: Path) -> bool: ...

    def disconnect(self) -> None: ...
```

```python
# src/core/interfaces/exporter.py
from typing import Protocol
from pathlib import Path
from src.core.models.document import DocumentResult

class Exporter(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def output_format(self) -> str: ...

    def export(self, document: DocumentResult, output_path: Path) -> Path: ...
```

```python
# src/core/interfaces/workflow.py
from typing import Protocol
from src.core.capabilities import Capability
from src.core.interfaces.pipeline import PipelineStep

class Workflow(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def description(self) -> str: ...

    @property
    def required_capabilities(self) -> set[Capability]: ...

    def build_steps(self) -> list[PipelineStep]: ...
```

```python
# src/core/interfaces/pipeline.py
from typing import Protocol
from src.core.models.document import DocumentResult

class PipelineStep(Protocol):
    @property
    def name(self) -> str: ...

    def execute(self, context: DocumentResult, **kwargs) -> DocumentResult: ...

    def can_execute(self, context: DocumentResult) -> bool: ...
```

### Models

```python
# src/core/models/document.py
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

@dataclass(frozen=True)
class DocumentResult:
    original_path: Path
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    anonymized: bool = False
    mapping: dict[str, str] | None = None
```

### Capabilities

```python
# src/core/capabilities.py
from enum import Flag, auto

class Capability(Flag):
    """Capacidades que um connector pode oferecer."""

    # Conversão
    MARKDOWN = auto()
    TEXT_EXTRACTION = auto()

    # OCR
    OCR_BASIC = auto()
    OCR_ADVANCED = auto()

    # Layout
    LAYOUT = auto()
    TABLES = auto()
    IMAGES = auto()

    # Anonimização
    ANONYMIZATION = auto()

    # Processamento
    BATCH = auto()
    ASYNC = auto()
    REMOTE = auto()

    # Formatos de entrada
    PDF = auto()
    DOCX = auto()
    ODT = auto()
    TXT = auto()
    HTML = auto()
    IMAGE = auto()
```

---

## Connectors

Connectors são pontos de conexão entre o sistema e fontes de processamento. Cada connector encapsula uma dependência tecnológica (PyMuPDF, Marker, Mistral OCR, etc.).

```python
# Exemplo: connectors/local/pymupdf_connector.py
from src.core.capabilities import Capability

class PyMuPDFConnector:
    @property
    def name(self) -> str:
        return "PyMuPDF"

    @property
    def capabilities(self) -> set[Capability]:
        return {Capability.PDF, Capability.TEXT_EXTRACTION, Capability.MARKDOWN}

    def connect(self) -> bool:
        return True  # Sempre disponível localmente

    def process(self, file_path, **kwargs):
        # Lógica de processamento com PyMuPDF
        ...

    def can_process(self, file_path) -> bool:
        return file_path.suffix.lower() == ".pdf"

    def disconnect(self) -> None:
        pass  # Sem recursos para liberar
```

---

## Registries (Catálogos)

Registries são catálogos puros. **Não resolvem** qual connector usar — apenas armazenam e listam implementações disponíveis.

```python
# src/registries/connector_registry.py
class ConnectorRegistry:
    """Catálogo de connectors. Não resolve, apenas armazena."""

    def __init__(self):
        self._connectors: dict[str, Connector] = {}

    def register(self, name: str, connector: Connector) -> None:
        self._connectors[name] = connector

    def get(self, name: str) -> Connector:
        return self._connectors[name]

    def list_all(self) -> dict[str, Connector]:
        return dict(self._connectors)

    def list_by_capability(self, capability: Capability) -> list[Connector]:
        return [
            c for c in self._connectors.values()
            if capability in c.capabilities
        ]
```

```python
# src/registries/workflow_registry.py
class WorkflowRegistry:
    """Catálogo de workflows."""

    def __init__(self):
        self._workflows: dict[str, type[Workflow]] = {}

    def register(self, name: str, workflow_class: type[Workflow]) -> None:
        self._workflows[name] = workflow_class

    def get(self, name: str) -> Workflow:
        return self._workflows[name]()

    def list_all(self) -> list[str]:
        return list(self._workflows.keys())
```

```python
# src/registries/exporter_registry.py
class ExporterRegistry:
    """Catálogo de exporters."""

    def __init__(self):
        self._exporters: dict[str, Exporter] = {}

    def register(self, name: str, exporter: Exporter) -> None:
        self._exporters[name] = exporter

    def get(self, name: str) -> Exporter:
        return self._exporters[name]

    def list_all(self) -> dict[str, Exporter]:
        return dict(self._exporters)
```

---

## Resolver (Resolução Baseada em Capabilities)

O Resolver é responsável por **encontrar o melhor connector** para uma necessidade específica. Ele combina capabilities com policies para tomar decisões.

```python
# src/resolver/capability_resolver.py
from src.core.capabilities import Capability
from src.registries.connector_registry import ConnectorRegistry
from src.policies.policy_engine import PolicyEngine
from src.core.interfaces.connector import Connector

class CapabilityResolver:
    """Resolve qual connector usar baseado em capabilities + policies."""

    def __init__(
        self,
        connector_registry: ConnectorRegistry,
        policy_engine: PolicyEngine,
    ):
        self._registry = connector_registry
        self._policies = policy_engine

    def resolve(
        self,
        required_capabilities: set[Capability],
        file_path: Path | None = None,
    ) -> Connector:
        """Encontra o melhor connector para as capabilities requeridas."""

        # 1. Buscar candidates que atendem TODAS as capabilities
        candidates = self._find_candidates(required_capabilities, file_path)

        if not candidates:
            raise NoConnectorFound(
                f"Nenhum connector para capabilities: {required_capabilities}"
            )

        # 2. Aplicar policies para filtrar/ordenar
        approved = self._policies.apply(candidates)

        if not approved:
            raise PolicyViolation(
                "Nenhum connector aprovado pelas policies ativas"
            )

        # 3. Retornar o melhor (preferência local > remoto)
        return self._rank(approved)

    def _find_candidates(
        self,
        capabilities: set[Capability],
        file_path: Path | None,
    ) -> list[Connector]:
        result = []
        for connector in self._registry.list_all().values():
            if not capabilities.issubset(connector.capabilities):
                continue
            if file_path and not connector.can_process(file_path):
                continue
            result.append(connector)
        return result

    def _rank(self, connectors: list[Connector]) -> Connector:
        """Preferência: local > remoto."""
        local = [c for c in connectors if Capability.REMOTE not in c.capabilities]
        if local:
            return local[0]
        return connectors[0]
```

---

## Policies (Regras de Processamento)

Policies são regras configuráveis que determinam **como** o sistema deve decidir. Elas são **desacopladas** de workflows e connectors — não conhecem nem uns nem outros.

### Princípio

> Policies decidem **se** um connector pode ser usado, não **como** ele processa.

### Interface Policy

```python
# src/policies/base.py
from typing import Protocol
from src.core.interfaces.connector import Connector

class Policy(Protocol):
    """Regra de processamento configurável."""

    @property
    def name(self) -> str: ...

    @property
    def description(self) -> str: ...

    def evaluate(self, connector: Connector) -> bool:
        """Retorna True se o connector é aprovado pela policy."""
        ...
```

### Policies Implementadas

```python
# src/policies/local_preference.py
from src.core.capabilities import Capability

class LocalPreferencePolicy:
    """Prefere processamento local sobre remoto."""

    @property
    def name(self) -> str:
        return "Preferência Local"

    @property
    def description(self) -> str:
        return "Prefere connectors locais quando disponíveis"

    def evaluate(self, connector: Connector) -> bool:
        # Sempre aprova — é preferência, não bloqueio
        return True

    def sort_key(self, connector: Connector) -> int:
        """Usado para ordenação: local=0, remoto=1."""
        if Capability.REMOTE in connector.capabilities:
            return 1
        return 0
```

```python
# src/policies/remote_prohibition.py
class RemoteProhibitionPolicy:
    """Proíbe uso de serviços externos."""

    @property
    def name(self) -> str:
        return "Proibição Remota"

    @property
    def description(self) -> str:
        return "Bloqueia connectors que enviam dados para serviços externos"

    def evaluate(self, connector: Connector) -> bool:
        return Capability.REMOTE not in connector.capabilities
```

```python
# src/policies/confirmation_required.py
class ConfirmationRequiredPolicy:
    """Exige confirmação do usuário para connectors remotos."""

    def __init__(self, confirmation_callback):
        self._confirm = confirmation_callback

    @property
    def name(self) -> str:
        return "Confirmação Obrigatória"

    @property
    def description(self) -> str:
        return "Pede confirmação antes de usar connectors remotos"

    def evaluate(self, connector: Connector) -> bool:
        if Capability.REMOTE not in connector.capabilities:
            return True  # Local sempre aprovado
        return self._confirm(connector.name)
```

### PolicyEngine

```python
# src/policies/policy_engine.py
class PolicyEngine:
    """Motor de policies. Aplica regras configuradas."""

    def __init__(self):
        self._policies: list[Policy] = []
        self._sort_key = None  # Opcional: função de ordenação

    def add_policy(self, policy: Policy) -> None:
        self._policies.append(policy)

    def remove_policy(self, policy_name: str) -> None:
        self._policies = [
            p for p in self._policies if p.name != policy_name
        ]

    def set_sort_key(self, key_fn) -> None:
        self._sort_key = key_fn

    def apply(self, connectors: list[Connector]) -> list[Connector]:
        """Aplica todas as policies e retorna connectors aprovados."""

        # 1. Filtrar por policies
        approved = [
            c for c in connectors
            if all(p.evaluate(c) for p in self._policies)
        ]

        # 2. Ordenar se sort_key definido
        if self._sort_key and approved:
            approved.sort(key=self._sort_key)

        return approved

    def list_policies(self) -> list[str]:
        return [p.name for p in self._policies]
```

### Exemplo de Configuração

```python
# Modo restritivo (apenas local)
policy_engine.add_policy(RemoteProhibitionPolicy())

# Modo com preferência local
policy_engine.add_policy(LocalPreferencePolicy())
policy_engine.set_sort_key(LocalPreferencePolicy().sort_key)

# Modo com confirmação
policy_engine.add_policy(
    ConfirmationRequiredPolicy(
        confirmation_callback=lambda name: show_confirm_dialog(name)
    )
)
```

---

## Workflows

Workflows definem **sequências de etapas** declarativamente. Cada workflow declara as capabilities que precisa, e o CapabilityResolver resolve qual connector usar.

```python
# workflows/base.py
from src.core.interfaces.pipeline import PipelineStep
from src.core.models.document import DocumentResult

class ProviderStep:
    """Step que usa um connector para processar."""

    def __init__(self, connector):
        self._connector = connector

    @property
    def name(self) -> str:
        return f"Processar com {self._connector.name}"

    def execute(self, context: DocumentResult, **kwargs) -> DocumentResult:
        return self._connector.process(context.original_path, **kwargs)

    def can_execute(self, context: DocumentResult) -> bool:
        return self._connector.can_process(context.original_path)
```

```python
# workflows/conversion.py
from src.core.capabilities import Capability

class ConversionWorkflow:
    """Workflow: Arquivo → Markdown."""

    @property
    def name(self) -> str:
        return "Conversão para Markdown"

    @property
    def description(self) -> str:
        return "Converte documentos para Markdown"

    @property
    def required_capabilities(self) -> set[Capability]:
        return {Capability.MARKDOWN}

    def build_steps(self) -> list[PipelineStep]:
        # Steps são criados dinamicamente pelo PipelineEngine
        # usando o CapabilityResolver
        return []  # Placeholder — engine resolve os steps
```

---

## Services (Orquestração)

### PipelineEngine

```python
# src/services/pipeline_engine.py
class PipelineEngine:
    """Executa workflows usando connectors resolvidos."""

    def __init__(
        self,
        resolver: CapabilityResolver,
        exporter_registry: ExporterRegistry,
        event_bus: EventBus,
    ):
        self._resolver = resolver
        self._exporters = exporter_registry
        self._events = event_bus

    def execute(
        self,
        workflow: Workflow,
        file_path: Path,
        config: dict,
    ) -> DocumentResult:
        """Executa um workflow em um arquivo."""

        self._events.emit(EventType.PIPELINE_STARTED, {
            "workflow": workflow.name,
            "file": file_path.name,
        })

        # 1. Resolver connector para capabilities do workflow
        connector = self._resolver.resolve(
            required_capabilities=workflow.required_capabilities,
            file_path=file_path,
        )

        # 2. Conectar
        connector.connect()

        try:
            # 3. Processar
            result = connector.process(file_path)

            self._events.emit(EventType.DOCUMENT_PROCESSED, {
                "file": file_path.name,
                "connector": connector.name,
            })

            # 4. Exportar (se configurado)
            for format_name, should_export in config.get("exports", {}).items():
                if should_export:
                    exporter = self._exporters.get(format_name)
                    exporter.export(result, config["output_path"])

            self._events.emit(EventType.PIPELINE_COMPLETED, {
                "workflow": workflow.name,
                "file": file_path.name,
            })

            return result

        except Exception as e:
            self._events.emit(EventType.PIPELINE_FAILED, {
                "error": str(e),
                "file": file_path.name,
            })
            raise

        finally:
            connector.disconnect()
```

### ProcessingService

```python
# src/services/processing_service.py
class ProcessingService:
    """Service layer — ponto de entrada único."""

    def __init__(
        self,
        pipeline_engine: PipelineEngine,
        workflow_registry: WorkflowRegistry,
        event_bus: EventBus,
    ):
        self._engine = pipeline_engine
        self._workflows = workflow_registry
        self._events = event_bus

    def process_file(
        self,
        file_path: Path,
        workflow_name: str,
        config: dict,
    ) -> DocumentResult:
        workflow = self._workflows.get(workflow_name)
        return self._engine.execute(workflow, file_path, config)

    def process_batch(
        self,
        files: list[Path],
        workflow_name: str,
        config: dict,
    ) -> list[DocumentResult]:
        results = []
        total = len(files)

        for i, file_path in enumerate(files, 1):
            self._events.emit(EventType.PROGRESS_UPDATED, {
                "current": i,
                "total": total,
                "file": file_path.name,
            })

            try:
                result = self.process_file(file_path, workflow_name, config)
                results.append(result)
            except Exception as e:
                self._events.emit(EventType.DOCUMENT_FAILED, {
                    "file": file_path.name,
                    "error": str(e),
                })

        return results

    def list_workflows(self) -> list[str]:
        return self._workflows.list_all()
```

### EventBus

```python
# src/services/event_bus.py
from enum import Enum, auto
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Any

class EventType(Enum):
    PIPELINE_STARTED = auto()
    PIPELINE_STEP_STARTED = auto()
    PIPELINE_STEP_COMPLETED = auto()
    PIPELINE_STEP_FAILED = auto()
    PIPELINE_COMPLETED = auto()
    PIPELINE_FAILED = auto()
    PIPELINE_CANCELLED = auto()

    DOCUMENT_RECEIVED = auto()
    DOCUMENT_PROCESSED = auto()
    DOCUMENT_FAILED = auto()

    PROGRESS_UPDATED = auto()

    STATUS_CHANGED = auto()
    LOG_ENTRY_ADDED = auto()
    RESULTS_READY = auto()
    STATS_UPDATED = auto()

@dataclass(frozen=True)
class Event:
    type: EventType
    data: Any
    timestamp: datetime
    source: str

Handler = Callable[[Event], None]

class EventBus:
    """Notificações. Não processa, apenas comunica."""

    def subscribe(self, event_type: EventType, handler: Handler) -> None: ...
    def unsubscribe(self, event_type: EventType, handler: Handler) -> None: ...
    def emit(self, event_type: EventType, data: Any = None, source: str = "") -> None: ...
    def clear(self) -> None: ...
```

---

## UI Layer (MVVM)

### Padrão

```
View observa ViewModel via signals/slots
ViewModel chama Service via interface
Service emite eventos no EventBus
ViewModel escuta eventos e atualiza View
```

### Estrutura

```
ui/
├── app.py                      # Bootstrap (cria tudo)
├── main_window.py              # Router entre views
├── views/                      # Telas (layout puro)
│   ├── home_view.py
│   ├── processing_view.py
│   └── results_view.py
├── viewmodels/                 # Estado + lógica UI
│   ├── home_viewmodel.py
│   ├── processing_viewmodel.py
│   └── results_viewmodel.py
├── dialogs/
├── widgets/
├── design_system/
└── resources/
```

### Regras

| Regra | Descrição |
|-------|-----------|
| Views são puras | Zero lógica de negócio, apenas layout |
| ViewModels expõem signals | Views observam via connect |
| ViewModels chamam services | Nunca acessam connectors diretamente |
| Widgets são atômicos | Reutilizáveis, sem estado de negócio |
| Design system é visual | Tokens, sem lógica |

---

## Bootstrap (App)

```python
# ui/app.py
def create_application() -> QMainWindow:
    """Factory que monta toda a aplicação."""

    # 1. Registries (catálogos)
    connector_registry = ConnectorRegistry()
    workflow_registry = WorkflowRegistry()
    exporter_registry = ExporterRegistry()

    # 2. Registrar implementações
    connector_registry.register("pymupdf", PyMuPDFConnector())
    connector_registry.register("markitdown", MarkItDownConnector())
    connector_registry.register("regex", RegexConnector())

    workflow_registry.register("conversion", ConversionWorkflow)
    workflow_registry.register("anonymization", AnonymizationWorkflow)
    workflow_registry.register("ocr", OCRWorkflow)

    exporter_registry.register("markdown", MarkdownExporter())
    exporter_registry.register("yaml", YAMLExporter())

    # 3. Policies
    policy_engine = PolicyEngine()
    policy_engine.add_policy(LocalPreferencePolicy())

    # 4. Resolver
    resolver = CapabilityResolver(connector_registry, policy_engine)

    # 5. Services
    event_bus = EventBus()
    pipeline_engine = PipelineEngine(resolver, exporter_registry, event_bus)
    processing_service = ProcessingService(pipeline_engine, workflow_registry, event_bus)

    # 6. ViewModels
    home_vm = HomeViewModel(processing_service)
    processing_vm = ProcessingViewModel(event_bus)
    results_vm = ResultsViewModel(event_bus)

    # 7. UI
    main_window = MainWindow(home_vm, processing_vm, results_vm)
    return main_window
```

---

## Fluxo Completo

```
Usuário seleciona arquivo + workflow
        │
        ▼
HomeView → HomeViewModel.select_files()
        │
        ▼
HomeViewModel → ProcessingService.process_file()
        │
        ▼
ProcessingService → PipelineEngine.execute()
        │
        ▼
PipelineEngine → CapabilityResolver.resolve()
        │                │
        │         ┌──────┴──────┐
        │         │             │
        │    Registry     PolicyEngine
        │    (lista)      (filtra)
        │         │             │
        │         └──────┬──────┘
        │                │
        │           Connector
        │                │
        ▼                ▼
PipelineEngine → Connector.process()
        │
        ▼
PipelineEngine → Exporter.export()
        │
        ▼
EventBus.emit(DOCUMENT_PROCESSED)
        │
        ▼
ProcessingViewModel escuta → atualiza ProcessingView
```

---

## Stack Tecnológica

| Componente | Tecnologia | Versão |
|------------|-----------|--------|
| Linguagem | Python | 3.10+ |
| UI | PySide6 | 6.11.1 |
| PDF | PyMuPDF (fitz) | 1.27.2.3 |
| Conversão | markitdown | 0.1.6 |
| YAML | PyYAML | 6.0.3 |
| HTML | beautifulsoup4 | 4.15.0 |
| Build | PyInstaller | (Windows) |
| Lint | ruff | (dev) |
| Testes | pytest | (dev) |

## Referências

- [DECISIONS](DECISIONS.md)
- [PROJECT_STATE](PROJECT_STATE.md)
- [TESTING](TESTING.md)
- [PLANO_MIGRACAO](PLANO_MIGRACAO.md)
