# TESTING

## Política de Testes Obrigatórios

**Data de Criação:** 2026-07-07
**Última Atualização:** 2026-07-07
**Status:** ATIVO - OBRIGATÓRIO

---

## Status Atual (Sprint 3)

| Métrica | Valor | Meta |
|---------|-------|------|
| Testes Unitários | 66 | - |
| Testes Passando | 66/66 (100%) | 100% |
| Cobertura | 68% | 80% |
| Lint Errors | 0 | 0 |

### Cobertura por Módulo

| Módulo | Cobertura | Status |
|--------|-----------|--------|
| core/capabilities | 100% | ✅ |
| core/models/document | 100% | ✅ |
| connectors/local/regex | 100% | ✅ |
| connectors/local/markitdown | 91% | ✅ |
| connectors/local/pymupdf | 75% | ⚠️ |
| exporters/markdown | 100% | ✅ |
| exporters/yaml | 100% | ✅ |
| policies/* | 79-87% | ✅ |
| registries/connector | 100% | ✅ |
| resolver/capability | 97% | ✅ |
| services/event_bus | 100% | ✅ |
| workflows/* | 86-93% | ✅ |

---

## Princípio Fundamental

**Test Driven Development (TDD) sempre que possível.**

Nenhuma Sprint poderá ser considerada concluída sem testes.

---

## Tipos de Teste Obrigatórios

### 1. Testes Unitários
- **Obrigatório:** SIM
- **Cobertura mínima:** 80%
- **Ferramenta:** pytest
- **O que testam:** Funções isoladas (converter, anonymizer, exporter)

### 2. Testes de Integração
- **Obrigatório:** SIM
- **Cobertura mínima:** 60%
- **Ferramenta:** pytest
- **O que testam:** Pipeline completo (converter → anonimizar → exportar)

### 3. Testes de Regressão
- **Obrigatório:** SIM
- **Quando:** Após cada correção de bug
- **Objetivo:** Impedir retorno do problema

### 4. Testes de Interface
- **Obrigatório:** Quando aplicável
- **Ferramenta:** pytest-qt
- **O que testam:** Interações básicas da UI

---

## Estrutura de Testes

```
tests/
├── unit/
│   ├── test_converter.py
│   ├── test_anonymizer.py
│   ├── test_patterns.py
│   ├── test_yaml_export.py
│   └── test_pipeline.py
├── integration/
│   ├── test_full_pipeline.py
│   └── test_file_processing.py
├── fixtures/
│   ├── sample.pdf
│   ├── sample.docx
│   ├── sample.txt
│   └── sample.html
└── conftest.py
```

---

## Convenções

### Nomenclatura
```python
# Arquivo: tests/unit/test_converter.py
class TestConverter:
    def test_converter_pdf_retorna_texto(self):
        ...
    
    def test_converter_pdf_arquivo_invalido_levanta_erro(self):
        ...
```

### Estrutura
```python
import pytest
from src.adapters.converters.pdf_converter import PDFConverter

class TestPDFConverter:
    @pytest.fixture
    def converter(self):
        return PDFConverter()
    
    def test_deve_converter_pdf_para_texto(self, converter):
        resultado = converter.convert("fixtures/sample.pdf")
        assert isinstance(resultado, str)
        assert len(resultado) > 0
    
    def test_deve_levantar_erro_para_arquivo_invalido(self, converter):
        with pytest.raises(FileNotFoundError):
            converter.convert("arquivo_inexistente.pdf")
```

---

## Cobertura

### Meta
- **Unitários:** > 80%
- **Integração:** > 60%
- **E2E:** Fluxos críticos

### Relatório
```bash
# Gerar relatório
pytest --cov=src --cov-report=html

# Abrir relatório
open htmlcov/index.html
```

---

## Comandos

```bash
# Rodar todos os testes
pytest

# Rodar testes unitários
pytest tests/unit/

# Rodar testes de integração
pytest tests/integration/

# Rodar com cobertura
pytest --cov=src --cov-report=term-missing

# Rodar teste específico
pytest tests/unit/test_converter.py::TestPDFConverter::test_deve_converter_pdf_para_texto

# Rodar com verbose
pytest -v

# Rodar com debug
pytest -s
```

---

## Fixtures

### conftest.py
```python
import pytest
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures"

@pytest.fixture
def sample_pdf():
    return FIXTURES_DIR / "sample.pdf"

@pytest.fixture
def sample_txt():
    return FIXTURES_DIR / "sample.txt"

@pytest.fixture
def temp_output(tmp_path):
    return tmp_path / "output"
```

---

## CI/CD

### GitHub Actions
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - run: pip install pytest pytest-cov ruff
      - run: ruff check .
      - run: pytest --cov=src --cov-report=term-missing
```

---

## Checklist de Testes

### Antes de Commit
- [ ] Testes unitários passando
- [ ] Testes de integração passando
- [ ] Cobertura mínima atingida

### Antes de Merge
- [ ] Todos os testes passando
- [ ] Testes E2E passando (se aplicável)
- [ ] Testes de regressão passando

### Antes de Deploy
- [ ] Todos os testes anteriores
- [ ] Testes manuais realizados

---

## Referências

- [Qualidade](docs/Qualidade.md)
- [Boas Práticas](docs/Boas_Praticas.md)
- [TESTING_POLICY](docs/TESTING_POLICY.md)

---

**IMPORTANTE:** Testes não são opcionais. São parte fundamental da qualidade do código.
