# Classificação de Problemas — Laboratório de Casos Reais
# Epic 4 — Sprint 4.0.0

## Categorias de Problemas

### □ Extração
Problemas relacionados à extração de texto do PDF.

- Texto faltando ou incompleto
- Caracteres especiais corrompidos
- Encoding incorreto
- Texto duplicado
- Ordem de leitura incorreta

**Exemplo:** "O texto da cláusula 4.2 não foi extraído."

---

### □ Layout
Problemas relacionados à preservação da estrutura visual.

- Colunas misturadas
- Cabeçalhos e rodapés incorretos
- Numeração de páginas perdida
- Espaçamento inconsistente
- Hierarquia de títulos errada

**Exemplo:** "O documento tem 3 colunas, mas o output mistura o texto."

---

### □ OCR
Problemas em documentos escaneados.

- Baixa qualidade de imagem
- Rotação incorreta
- Manchas e ruído
- Fontes não reconhecidas
- Tabelas não detectadas

**Exemplo:** "O PDF escaneado tem resolução de 150dpi, insuficiente para OCR."

---

### □ Anonimização
Problemas com a detecção ou substituição de dados sensíveis.

- CPF/CNPJ não detectado
- Nome não anonimizado
- Endereço parcialmente anonimizado
- Data de nascimento exposta
- Número de processo não detectado

**Exemplo:** "O CPF 123.456.789-00 aparece no output sem anonimização."

---

### □ Exportação
Problemas na geração do output final.

- Markdown mal formatado
- Tabela quebrada
- Link incorreto
- Imagem não incluída
- Encoding UTF-8 perdido

**Exemplo:** "A tabela de valores aparece como texto corrido."

---

### □ Benchmark
Problemas com a infraestrutura de teste.

- Engine não disponível
- Timeout na conversão
- Memória insuficiente
- Arquivo corrompido
- Permissão negada

**Exemplo:** "O engine MinerU não está instalado no ambiente."

---

## Severidade

| Nível | Descrição |
|-------|-----------|
| **Crítico** | Dados pessoais expostos (LGPD) |
| **Alto** | Informação jurídica perdida ou incorreta |
| **Médio** | Formatação compromete legibilidade |
| **Baixo** | Problema cosmético, não afeta uso |
| **Info** | Observação, não é bug |

---

## Formato de Registro

Para cada problema encontrado, registre:

```
### PROB-{NNN}

- **Categoria:** {Extração|Layout|OCR|Anonimização|Exportação|Benchmark}
- **Severidade:** {Crítico|Alto|Médio|Baixo|Info}
- **Documento:** {document_id}
- **Engine:** {engine_name}
- **Descrição:** {descrição concisa}
- **Causa Provável:** {hipótese}
- **Possível Solução:** {abordagem}
- **Necessita Novo Engine:** {Sim|Não|Parcialmente}
```
