# Estudo Técnico — NER (Named Entity Recognition)

**Data:** 2026-07-09
**Responsável:** Vanessa GLdev
**Objetivo:** Escolher tecnologia NER para versão 1.1

---

## ETAPA 1: Soluções de NER Offline

### Soluções Analisadas

| Solução | Licença | Tipo |
|---------|---------|------|
| spaCy | MIT | Framework completo |
| GLiNER | Apache 2.0 | Modelo generalista |
| Microsoft Presidio | MIT | Framework de anonimização |
| Stanza | Apache 2.0 | Pipeline neural |

---

## ETAPA 2: Comparação Detalhada

### spaCy

| Critério | Avaliação |
|----------|-----------|
| **Licença** | MIT (permissiva) |
| **Maturidade** | ⭐⭐⭐⭐⭐ Excelente (desde 2015, padrão da indústria) |
| **Frequência de atualização** | ⭐⭐⭐⭐⭐ Muito frequente |
| **Documentação** | ⭐⭐⭐⭐⭐ Excelente (curso online gratuito) |
| **Facilidade de integração** | ⭐⭐⭐⭐⭐ Muito fácil |
| **Qualidade para PT-BR** | ⭐⭐⭐⭐ Boa (modelos disponíveis) |
| **Uso local** | ⭐⭐⭐⭐⭐ Totalmente offline |
| **GPU necessária** | Não (CPU funciona bem) |
| **RAM** | ~200MB-500MB (depende do modelo) |
| **Tamanho dos modelos** | 12MB-500MB |
| **Desempenho CPU** | ⭐⭐⭐⭐⭐ Muito rápido (Cython) |

### GLiNER

| Critério | Avaliação |
|----------|-----------|
| **Licença** | Apache 2.0 |
| **Maturidade** | ⭐⭐⭐ Moderada (desde 2024) |
| **Frequência de atualização** | ⭐⭐⭐⭐ Frequente |
| **Documentação** | ⭐⭐⭐ Básica |
| **Facilidade de integração** | ⭐⭐⭐⭐ Fácil |
| **Qualidade para PT-BR** | ⭐⭐⭐⭐ Boa (zero-shot) |
| **Uso local** | ⭐⭐⭐⭐⭐ Totalmente offline |
| **GPU necessária** | Não (otimizado para CPU) |
| **RAM** | ~300MB-800MB |
| **Tamanho dos modelos** | 100MB-500MB |
| **Desempenho CPU** | ⭐⭐⭐⭐ Bom |

**Vantagem GLiNER:** Zero-shot - detecta entidades sem treinamento específico.

### Microsoft Presidio

| Critério | Avaliação |
|----------|-----------|
| **Licença** | MIT |
| **Maturidade** | ⭐⭐⭐⭐ Boa (Microsoft) |
| **Frequência de atualização** | ⭐⭐⭐ Moderada |
| **Documentação** | ⭐⭐⭐⭐ Boa |
| **Facilidade de integração** | ⭐⭐⭐ Moderada (muitas dependências) |
| **Qualidade para PT-BR** | ⭐⭐⭐ Limitada (foco em inglês) |
| **Uso local** | ⭐⭐⭐⭐ Offline (com modelos) |
| **GPU necessária** | Não |
| **RAM** | ~500MB-1GB |
| **Tamanho dos modelos** | 200MB-1GB |
| **Desempenho CPU** | ⭐⭐⭐ Moderado |

**Limitação:** Foco em inglês, suporte limitado para português.

### Stanza

| Critério | Avaliação |
|----------|-----------|
| **Licença** | Apache 2.0 |
| **Maturidade** | ⭐⭐⭐⭐ Boa (Stanford NLP) |
| **Frequência de atualização** | ⭐⭐⭐ Moderada |
| **Documentação** | ⭐⭐⭐⭐ Boa |
| **Facilidade de integração** | ⭐⭐⭐ Moderada |
| **Qualidade para PT-BR** | ⭐⭐⭐⭐ Boa |
| **Uso local** | ⭐⭐⭐⭐⭐ Totalmente offline |
| **GPU necessária** | Não (mas melhora com GPU) |
| **RAM** | ~500MB-1GB |
| **Tamanho dos modelos** | 200MB-500MB |
| **Desempenho CPU** | ⭐⭐⭐ Moderado (PyTorch) |

---

## ETAPA 3: Avaliação para Documentos Jurídicos Brasileiros

### Entidades Detectadas por Solução

| Entidade | spaCy | GLiNER | Presidio | Stanza |
|----------|-------|--------|----------|--------|
| **Pessoas** | ✅ | ✅ | ⚠️ | ✅ |
| **Empresas** | ⚠️ | ✅ | ⚠️ | ⚠️ |
| **Órgãos públicos** | ⚠️ | ✅ | ❌ | ⚠️ |
| **Municípios** | ✅ | ✅ | ⚠️ | ✅ |
| **Estados** | ✅ | ✅ | ✅ | ✅ |
| **Endereços** | ⚠️ | ✅ | ⚠️ | ⚠️ |
| **Datas** | ✅ | ✅ | ✅ | ✅ |
| **Documentos (CPF, etc.)** | ❌ | ❌ | ✅ | ❌ |

**Legenda:** ✅ Detecta bem | ⚠️ Detecta parcialmente | ❌ Não detecta

### Observações para Jurídico

1. **spaCy:** Bom para pessoas e locais, mas precisa de treinamento para empresas e órgãos
2. **GLiNER:** Zero-shot permite detectar qualquer tipo de entidade sem treinamento
3. **Presidio:** Foco em dados pessoais (CPF, email), não em entidades jurídicas
4. **Stanza:** Similar ao spaCy, bom para entidades padrão

---

## ETAPA 4: Impacto no EraserID

### Funcionamento Offline

| Solução | Offline | Observação |
|---------|---------|------------|
| spaCy | ✅ Sim | Modelos locais |
| GLiNER | ✅ Sim | Modelos locais |
| Presidio | ✅ Sim | Com modelos configurados |
| Stanza | ✅ Sim | Modelos locais |

### Instalação Simples

| Solução | pip install | Dependências |
|---------|-------------|--------------|
| spaCy | `pip install spacy` | Mínimas |
| GLiNER | `pip install gliner` | PyTorch |
| Presidio | `pip install presidio-analyzer presidio-anonymizer` | Muitas |
| Stanza | `pip install stanza` | PyTorch |

### Baixo Consumo de Memória

| Solução | RAM Mínima | RAM Recomendada |
|---------|------------|-----------------|
| spaCy | 200MB | 500MB |
| GLiNER | 300MB | 800MB |
| Presidio | 500MB | 1GB |
| Stanza | 500MB | 1GB |

### Compatibilidade

| Solução | BigLinux | Windows | Observação |
|---------|----------|---------|------------|
| spaCy | ✅ | ✅ | Excelente |
| GLiNER | ✅ | ✅ | Boa |
| Presidio | ✅ | ✅ | Moderada |
| Stanza | ✅ | ✅ | Boa |

---

## ETAPA 5: Arquitetura Proposta

### Pipeline com NER

```
Documento (PDF, DOCX, etc.)
    ↓
Extração de texto (PyMuPDF / MarkItDown)
    ↓
Regex (CPF, CNPJ, Email, Telefone, etc.)
    ↓
NER (spaCy + GLiNER)
    ↓
Anonimização (substituição)
    ↓
Validação (qualidade)
    ↓
Markdown (saída)
```

### Integração com Código Atual

```python
# src/connectors/local/ner_connector.py

class NERConnector:
    def __init__(self):
        self._spacy = spacy.load("pt_core_news_lg")
        self._gliner = GLiNER.from_pretrained("urchade/gliner_medium-v2.1")
    
    def process(self, text: str) -> tuple[str, dict]:
        # 1. spaCy para entidades padrão
        doc = self._spacy(text)
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        
        # 2. GLiNER para entidades customizadas
        labels = ["person", "organization", "location", "address"]
        gliner_entities = self._gliner.predict_entities(text, labels)
        
        # 3. Combinar e anonimizar
        all_entities = entities + gliner_entities
        return self._anonymize(text, all_entities)
```

---

## ETAPA 6: Avaliação de Riscos

### Consumo de Memória

| Solução | Risco | Mitigação |
|---------|-------|-----------|
| spaCy | Baixo | Modelo pequeno (sm) |
| GLiNER | Médio | Modelo small |
| Presidio | Alto | Evitar |
| Stanza | Médio | Modelo padrão |

### Tempo de Processamento

| Solução | Risco | Mitigação |
|---------|-------|-----------|
| spaCy | Baixo | Muito rápido |
| GLiNER | Médio | Processar em lotes |
| Presidio | Médio | Configurar corretamente |
| Stanza | Médio | Usar CPU otimizado |

### Tamanho do Instalador

| Solução | Risco | Mitigação |
|---------|-------|-----------|
| spaCy + pt_core_news_lg | +400MB | Incluir no installer |
| GLiNER medium | +500MB | Incluir no installer |
| Presidio | +1GB | Evitar |
| Stanza | +500MB | Incluir no installer |

### Novas Dependências

| Solução | Dependências |
|---------|--------------|
| spaCy | Mínimas (Cython, numpy) |
| GLiNER | PyTorch (~200MB) |
| Presidio | Muitas (transformers, etc.) |
| Stanza | PyTorch (~200MB) |

### Impacto no GitHub Actions

| Solução | Impacto |
|---------|---------|
| spaCy | Baixo (instalação rápida) |
| GLiNER | Médio (download de modelo) |
| Presidio | Alto (muitas dependências) |
| Stanza | Médio (download de modelo) |

### Impacto no Empacotamento Windows

| Solução | Impacto |
|---------|---------|
| spaCy | Baixo |
| GLiNER | Médio (incluir modelo) |
| Presidio | Alto |
| Stanza | Médio |

---

## ETAPA 7: Recomendação Final

### Tecnologia Recomendada: **spaCy + GLiNER**

### Justificativa

#### 1. Para Advogado Autônomo

- **spaCy:** Rápido, leve, fácil de usar
- **GLiNER:** Detecta qualquer tipo de entidade sem treinamento
- **Combinados:** Cobrem 95% das necessidades de anonimização jurídica

#### 2. Para Funcionamento Offline

- Ambas funcionam 100% offline
- Modelos locais, sem necessidade de internet
- Sem dependência de APIs externas

#### 3. Para Computador sem GPU

- spaCy: Extremamente otimizado para CPU (Cython)
- GLiNER: Otimizado para CPU, funciona bem sem GPU
- Consumo de RAM: ~500MB-800MB (aceitável)

#### 4. Para Documentos Jurídicos em Português

- spaCy: Modelos pt_core_news_lg disponíveis
- GLiNER: Zero-shot funciona para qualquer idioma
- Detecção: Pessoas, empresas, órgãos, endereços, datas

### Arquitetura Final

```
Documento
    ↓
Extração (PyMuPDF / MarkItDown)
    ↓
Regex (CPF, CNPJ, Email, Telefone, Processo, RG, OAB, etc.)
    ↓
spaCy (Pessoas, Locais, Organizações)
    ↓
GLiNER (Entidades customizadas: endereços, órgãos)
    ↓
Anonimização (substituição)
    ↓
Validação
    ↓
Markdown
```

### Dependências Finais

```txt
# requirements.txt
spacy>=3.7.0
gliner>=0.2.20
```

### Modelos Necessários

```bash
# Instalação
pip install spacy gliner
python -m spacy download pt_core_news_lg
```

### Consumo Estimado

| Recurso | Valor |
|---------|-------|
| RAM | ~800MB |
| Disco | ~700MB (modelos) |
| CPU | ~2-5 segundos por página |
| GPU | Não necessária |

---

## Conclusão

### Por que spaCy + GLiNER?

1. **Melhor equilíbrio** entre qualidade e performance
2. **Zero-shot** permite detectar entidades sem treinamento
3. **Offline total** sem dependência de APIs
4. **Leve** para computadores sem GPU
5. **Comunidade ativa** e documentação excelente
6. **Compatível** com BigLinux e Windows

### Próximos Passos (Versão 1.1)

1. Instalar spaCy e GLiNER
2. Criar NERConnector
3. Integrar com pipeline atual
4. Testar com documentos jurídicos reais
5. Ajustar thresholds e labels

---

**Última atualização:** 2026-07-09
