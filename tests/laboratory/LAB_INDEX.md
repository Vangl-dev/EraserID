# LAB_INDEX.md — Índice do Laboratório de Casos Reais

**EraserID — Epic 4, Sprint 4.0.1**

---

## Visão Geral

O Laboratório de Casos Reais é a suíte permanente de validação do EraserID.
Todo engine novo deve processar os documentos CORE com qualidade mínima aceitável.

**Total de documentos:** 14
- CORE: 5 (obrigatórios)
- EXTENDED: 5 (opcionais)
- EXPERIMENTAL: 4 (casos extremos)

---

## Critérios de Entrada

Um documento é incluído se atender NO MÍNIMO um critério:

| # | Critério | Descrição |
|---|----------|-----------|
| 1 | Recorrência | Documento frequentemente processado na advocacia |
| 2 | Layout representativo | Estrutura visual comum no domínio jurídico |
| 3 | Dificuldade técnica | Conversão desafiadora para engines atuais |
| 4 | Relevância jurídica | Documento com impacto em casos reais |
| 5 | Cobertura de gap | Preenche lacuna no universo documental |

---

## Níveis

### CORE — Obrigatórios

Documentos que TODO engine deve processar. Testes de regressão rodam
automaticamente. Bloqueia release se falhar.

| ID | Arquivo | Categoria | Dificuldade | Engine Esperado |
|----|---------|-----------|-------------|-----------------|
| DOC-001 | jucesp_simples.pdf | jucesp | easy | PyMuPDF |
| DOC-002 | acordao_simples.pdf | tribunais | easy | PyMuPDF |
| DOC-003 | contrato_consultoria.pdf | contratos | easy | PyMuPDF |
| DOC-004 | peticao_simples.pdf | peticoes | easy | PyMuPDF |
| DOC-005 | matricula_simples.pdf | matriculas | easy | PyMuPDF |

### EXTENDED — Opcionais

Documentos que o engine deve processar se capaz. Testes rodam em suite
estendida. Qualidade desejada, não bloqueante.

| ID | Arquivo | Categoria | Dificuldade | Engine Esperado |
|----|---------|-----------|-------------|-----------------|
| DOC-006 | jucesp_escaneado.pdf | digitalizados | medium | OCR |
| DOC-007 | contrato_multi_coluna.pdf | contratos | hard | PyMuPDF |
| DOC-008 | acordao_completo.pdf | tribunais | hard | PyMuPDF |
| DOC-009 | inventario_simples.pdf | inventarios | medium | PyMuPDF |
| DOC-010 | inventario_tabelas.pdf | inventarios | hard | PyMuPDF |

### EXPERIMENTAL — Casos Extremos

Documentos de referência para desenvolvimento. Sem exigência de
qualidade mínima. Documenta limitações conhecidas.

| ID | Arquivo | Categoria | Dificuldade | Engine Esperado |
|----|---------|-----------|-------------|-----------------|
| DOC-011 | peticao_anexos.pdf | peticoes | hard | PyMuPDF |
| DOC-012 | contrato_digitalizado.pdf | contratos | hard | OCR |
| DOC-013 | acordao_tabelas.pdf | tribunais | extreme | PyMuPDF |
| DOC-014 | matricula_historico.pdf | matriculas | medium | PyMuPDF |

---

## Métricas Mínimas por Documento

### DOC-001: jucesp_simples.pdf (CORE)

| Métrica | Mínimo |
|---------|--------|
| Processos CNJ | 0 |
| CPFs | 0 |
| CNPJs | ≥ 1 |
| Artigos | 0 |
| Datas | ≥ 1 |
| Valores | 0 |
| Estrutura | Tabelas preservadas, campos identificáveis |

### DOC-002: acordao_simples.pdf (CORE)

| Métrica | Mínimo |
|---------|--------|
| Processos CNJ | ≥ 1 |
| CPFs | 0 |
| CNPJs | 0 |
| Artigos | ≥ 3 |
| Datas | ≥ 2 |
| Valores | 0 |
| Estrutura | Hierarquia de títulos preservada |

### DOC-003: contrato_consultoria.pdf (CORE)

| Métrica | Mínimo |
|---------|--------|
| Processos CNJ | 0 |
| CPFs | ≥ 2 |
| CNPJs | ≥ 1 |
| Artigos | 0 |
| Datas | ≥ 3 |
| Valores | ≥ 2 |
| Estrutura | Cláusulas numeradas, tabelas intactas |

### DOC-004: peticao_simples.pdf (CORE)

| Métrica | Mínimo |
|---------|--------|
| Processos CNJ | ≥ 1 |
| CPFs | ≥ 1 |
| CNPJs | 0 |
| Artigos | ≥ 2 |
| Datas | ≥ 1 |
| Valores | 0 |
| Estrutura | Endereçamento preservado, parágrafos intactos |

### DOC-005: matricula_simples.pdf (CORE)

| Métrica | Mínimo |
|---------|--------|
| Processos CNJ | 0 |
| CPFs | ≥ 1 |
| CNPJs | 0 |
| Artigos | 0 |
| Datas | ≥ 3 |
| Valores | ≥ 1 |
| Estrutura | Campos identificáveis, histórico cronológico |

---

## Por que cada documento faz parte da suíte

### DOC-001: jucesp_simples.pdf

**Critérios atendidos:** Recorrência, Layout representativo

Fichas cadastrais da JUCESP são processadas diariamente em escritórios
que atendem empresas. A estrutura chave-valor é representativa de
documentos deRegistro Público. É o baseline para testar extração de
campos estruturados.

### DOC-002: acordao_simples.pdf

**Critérios atendidos:** Recorrência, Relevância jurídica

Acórdãos são o documento mais processado em escritórios de advocacia
contenciosa. Cada caso gera dezenas de acórdãos. A estrutura narrativa
com fundamentação jurídica é única do domínio judicial.

### DOC-003: contrato_consultoria.pdf

**Critérios atendidos:** Recorrência, Layout representativo

Contratos são a espinha dorsal da prática jurídica. A combinação de
cláusulas textuais com tabelas de valores testa a capacidade de
preservar estrutura mista (narrativa + dados).

### DOC-004: peticao_simples.pdf

**Critérios atendidos:** Recorrência, Relevância jurídica

Petições iniciais são o gateway de todo processo judicial. O
endereçamento (Juízo, Vara, Seção) é crítico para identificação
do foro. A estrutura narrativa é representativa de todo o sistema
de petição brasileiro.

### DOC-005: matricula_simples.pdf

**Critérios atendidos:** Layout representativo, Cobertura de gap

Matrículas são essenciais em Direito Imobiliário e Direito de
Família. A estrutura de campos registrais é única e diferente
de outros documentos jurídicos. Preenche a lacuna de documentos
de cartório no laboratório.

### DOC-006: jucesp_escaneado.pdf

**Critérios atendidos:** Dificuldade técnica, Cobertura de gap

Documentos escaneados são comuns em acervos antigos e processos
que envolvem documentos originais perdidos. Testa a capacidade
de OCR, que é um gap crítico nos engines atuais.

### DOC-007: contrato_multi_coluna.pdf

**Critérios atendidos:** Dificuldade técnica, Layout representativo

Contratos complexos frequentemente usam layout multi-coluna para
economia de espaço. A preservação da ordem de leitura é um
desafio técnico conhecido em extração de PDFs.

### DOC-008: acordao_completo.pdf

**Critérios atendidos:** Dificuldade técnica, Recorrência

Acórdãos extensos (10+ páginas) são comuns em tribunais
superiores. A preservação de hierarquia e referências normativas
em documentos longos é um teste de robustez.

### DOC-009: inventario_simples.pdf

**Critérios atendidos:** Recorrência, Layout representativo

Inventários envolvem múltiplas partes e bens. As tabelas de
bens e valores monetários são representativas de documentos
com dados estruturados misturados com narrativa.

### DOC-010: inventario_tabelas.pdf

**Critérios atendidos:** Dificuldade técnica, Cobertura de gap

Inventários complexos com múltiplas tabelas e colunas são um
caso extremo de extração estruturada. Testa limites de
preservação de layout tabular.

### DOC-011: peticao_anexos.pdf

**Critérios atendidos:** Dificuldade técnica, Relevância jurídica

Petições com anexos misturam diferentes tipos de documentos
dentro de um mesmo PDF. A capacidade de separar e preservar
a hierarquia é um caso extremo relevante.

### DOC-012: contrato_digitalizado.pdf

**Critérios atendidos:** Dificuldade técnica, Recorrência

Contratos antigos frequentemente só existem em versão escaneada.
A combinação de OCR com extração de dados jurídicos (CPFs,
valores, datas) é um caso extremo crítico.

### DOC-013: acordao_tabelas.pdf

**Critérios atendidos:** Dificuldade técnica, Cobertura de gap

Acórdãos trabalhistas frequentemente contêm tabelas de cálculos
complexos. A混合 de narrativa jurídica e dados tabulares é um
caso extremo que nenhum engine atual resolve bem.

### DOC-014: matricula_historico.pdf

**Critérios atendidos:** Dificuldade técnica, Recorrência

Matrículas antigas podem ter décadas de histórico de
transmissões. A preservação de cronologia em documentos longos
é um teste de preservação temporal.

---

## Distribuição por Categoria

| Categoria | CORE | EXTENDED | EXPERIMENTAL | Total |
|-----------|------|----------|--------------|-------|
| jucesp | 1 | 0 | 0 | 1 |
| tribunais | 1 | 1 | 1 | 3 |
| contratos | 1 | 1 | 1 | 3 |
| inventarios | 0 | 2 | 0 | 2 |
| matriculas | 1 | 0 | 1 | 2 |
| peticoes | 1 | 0 | 1 | 2 |
| digitalizados | 0 | 1 | 0 | 1 |
| **Total** | **5** | **5** | **4** | **14** |

---

## Gap Analysis — Categorias Ausentes

O laboratório atual **NÃO representa adequadamente** o universo
documental completo do EraserID. As seguintes categorias ainda
precisam ser adicionadas:

| Categoria | Prioridade | Justificativa |
|-----------|------------|---------------|
| **Certidões** | Alta | Certidões de nascimento, casamento, óbito são recorrentes em Direito de Família |
| **Mandados** | Alta | Mandados de citação e intimação são essenciais em processo judicial |
| **Despachos** | Média | Despachos judiciais são frequentes e têm estrutura específica |
| **Sentenças** | Média | Diferente de acórdãos, sentenças de primeiro grau têm estrutura própria |
| **Recursos** | Média | Apelações, agravo de instrumento têm estrutura hierárquica complexa |
| **Procurações** | Baixa | Procurações são simples mas recorrentes |
| **Atas de Audiência** | Baixa | Atas testam extração de diálogo e cronologia |

**Recomendação:** Adicionar pelo menos Certidões e Mandados como
documentos EXTENDED no próximo ciclo de curadoria.

---

## Motor de Execução

```bash
# Executar benchmark completo
python -m tests.laboratory.run_benchmark

# Executar apenas CORE
python -m tests.laboratory.run_benchmark --tier core

# Executar CORE + EXTENDED
python -m tests.laboratory.run_benchmark --tier extended
```

---

*Índice gerado pelo Laboratório de Casos Reais.*
*Última atualização: 2026-07-15*
