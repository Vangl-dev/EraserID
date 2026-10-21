# DATA_SOURCES

## Visão Geral

Este documento lista todas as fontes de dados utilizadas pelo projeto.

## Fontes de Dados Internas

### Arquivos de Entrada
| Formato | Extensão | Biblioteca | Status |
|---------|----------|-----------|--------|
| PDF | .pdf | PyMuPDF (fitz) | Ativo |
| DOCX | .docx | markitdown | Ativo |
| ODT | .odt | markitdown | Ativo |
| TXT | .txt | markitdown | Ativo |
| HTML | .html, .htm | markitdown | Ativo |

### Arquivos de Saída
| Formato | Extensão | Biblioteca | Status |
|---------|----------|-----------|--------|
| Markdown | .md | ( nativo) | Ativo |
| Markdown Anonimizado | _anon.md | ( nativo) | Ativo |
| YAML | _mapa.yml | PyYAML | Ativo |

### Configurações
| Campo | Local | Formato | Status |
|-------|-------|---------|--------|
| Pasta de saída | QSettings | string | Ativo |
| Gerar MD | QSettings | bool | Ativo |
| Gerar Anon | QSettings | bool | Ativo |
| Gerar YAML | QSettings | bool | Ativo |

---

## Fontes de Dados Externas

### Bibliotecas

#### PyMuPDF (fitz)
| Campo | Valor |
|-------|-------|
| **Versão** | 1.27.2.3 |
| **Uso** | Extração de texto de PDF |
| **Status** | Ativo |

#### markitdown
| Campo | Valor |
|-------|-------|
| **Versão** | 0.1.6 |
| **Uso** | Conversão DOCX/ODT/TXT/HTML |
| **Status** | Ativo |

#### PyYAML
| Campo | Valor |
|-------|-------|
| **Versão** | 6.0.3 |
| **Uso** | Exportação de mapeamento |
| **Status** | Ativo |

#### beautifulsoup4
| Campo | Valor |
|-------|-------|
| **Versão** | 4.15.0 |
| **Uso** | Processamento HTML (dependência do markitdown) |
| **Status** | Ativo |

#### PySide6
| Campo | Valor |
|-------|-------|
| **Versão** | 6.11.1 |
| **Uso** | Interface gráfica |
| **Status** | Ativo |

---

## Modelos de Dados

### DocumentResult (Proposto)
```python
@dataclass
class DocumentResult:
    original_path: Path
    markdown_text: str
    anonymized_text: Optional[str]
    mapping: Optional[AnonymizationMapping]
    metadata: Dict[str, Any]
```

### AnonymizationMapping (Proposto)
```python
@dataclass
class AnonymizationMapping:
    entries: Dict[str, str]  # chave -> valor original
    counts: Dict[str, int]   # tipo -> quantidade
```

---

## Backup

### Configuração
| Campo | Valor |
|-------|-------|
| **Código** | Git (contínuo) |
| **Configurações** | QSettings (local) |
| **Recursos** | Git (contínuo) |

---

## Contatos

| Papel | Nome | Contato |
|-------|------|---------|
| Desenvolvedor | VanglDev | https://github.com/vangldev |

---

**Última atualização:** 2026-07-07
