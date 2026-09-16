import re
import time
from pathlib import Path

import fitz

from src.core.capabilities import Capability
from src.core.models.document import DocumentResult, ConversionMetrics


RE_UPPER_LINE = re.compile(r"^[A-ZÁÉÍÓÚÃÕÇ]{4,}[\sA-ZÁÉÍÓÚÃÕÇ]*$")
RE_CLAUSULA = re.compile(
    r"^(CLÁUSULA|CLAUSULA|ARTIGO|ART\.|PARÁGRAFO|PARAGRAFO|SEÇÃO|SECAO|CAPÍTULO|CAPITULO)\s",
    re.IGNORECASE,
)
RE_NUM_ITEM = re.compile(r"^(\d+)\.\s*[-–]?\s*(.+)")
RE_SUB_ITEM = re.compile(r"^\s+(\d+\.\d+)\s*[-–]?\s*(.+)")
RE_EMPTY = re.compile(r"^\s*$")
RE_ONLY_NUM = re.compile(r"^\d+\s*$")

RE_PAGE_NUM = re.compile(
    r"^(Fls\.?:?\s*\d+|ID\.\s*\S+\s*-\s*Pág\.\s*\d+|"
    r"Número do (processo|documento):\s*\S+|"
    r"https?://\S+|"
    r"Assinado eletronicamente por:.*|"
    r"PAGINA_CAPA_PROCESSO_PJE)\s*$"
)

RE_LETTER_ITEM = re.compile(
    r"^([a-z])\)\s+(.+)", re.IGNORECASE
)

RE_PAREN_ITEM = re.compile(
    r"^\((\d+[a-z]?)\)\s+(.+)", re.IGNORECASE
)

RE_ROMAN = re.compile(
    r"^(X{0,3})(IX|IV|V?I{0,3})\s*[-–.]\s*(.+)", re.IGNORECASE
)

RE_SECTION_HEADER = re.compile(
    r"^(DOS?\s|DAS?\s|DA[S]?\s|DO\s|DOS\s|DAS\s)", re.IGNORECASE
)

RE_SPECIAL_HEADERS = re.compile(
    r"^(PRELIMINARMENTE|MÉRITO|CONCLUSÃO|"
    r"SENTENÇA|ACÓRDÃO(\s|$)|EMENTA|RELATÓRIO|VOTO|DIVISÃO|"
    r"DISPOSITIVO)\s?", re.IGNORECASE
)

RE_MAYUSCULA_HEADER = re.compile(
    r"^[A-ZÁÉÍÓÚÃÕÇ][A-ZÁÉÍÓÚÃÕÇ\s]{2,}$"
)


def _extrair_blocos_pdf(pdf_path: str) -> list[dict]:
    """Extrai blocos de texto do PDF com metadados de posição e fonte."""
    doc = fitz.open(pdf_path)
    todos_blocos = []

    for pagina_idx, pagina in enumerate(doc):
        pagina_altura = pagina.rect.height
        dados = pagina.get_text("dict")

        for bloco in dados["blocks"]:
            if bloco["type"] != 0:
                continue

            linhas_texto = []
            fonte_maior = 0.0
            flags_maior = 0
            fonte_nome = ""

            for linha in bloco["lines"]:
                partes = []
                for span in linha["spans"]:
                    partes.append(span["text"])
                    if span["size"] > fonte_maior:
                        fonte_maior = span["size"]
                        flags_maior = span["flags"]
                        fonte_nome = span["font"]
                linhas_texto.append(" ".join(partes).strip())

            texto_completo = " ".join(linhas_texto)
            if not texto_completo.strip():
                continue

            x0, y0, x1, y1 = bloco["bbox"]
            largura_bloco = x1 - x0
            centro_x = (x0 + x1) / 2
            eh_centralizado = abs(centro_x - pagina_altura / 2) < 50 or largura_bloco < 200

            todos_blocos.append({
                "texto": texto_completo,
                "linhas": linhas_texto,
                "y0": y0,
                "y1": y1,
                "x0": x0,
                "x1": x1,
                "altura": y1 - y0,
                "largura": largura_bloco,
                "centralizado": eh_centralizado,
                "fonte_tamanho": fonte_maior,
                "fonte_flags": flags_maior,
                "fonte_nome": fonte_nome,
                "pagina": pagina_idx,
                "num_linhas": len(linhas_texto),
            })

    doc.close()
    return todos_blocos


def _eh_numero_pagina(texto: str) -> bool:
    """Verifica se o texto é um número de página ou rodapé."""
    return bool(RE_PAGE_NUM.match(texto.strip()))


def _mesclar_palavras_separadas(linhas: list[str]) -> list[str]:
    """Junta palavras que foram quebradas entre linhas."""
    if not linhas:
        return linhas

    resultado = [linhas[0]]

    for i in range(1, len(linhas)):
        atual = linhas[i]
        anterior = resultado[-1]

        termina_minuscula = (
            anterior
            and anterior[-1].islower()
            and not anterior.endswith(".")
            and not anterior.endswith(":")
            and not anterior.endswith(";")
        )

        comeca_minuscula = (
            atual
            and atual[0].islower()
            and not RE_LETTER_ITEM.match(atual)
            and not RE_PAREN_ITEM.match(atual)
            and not RE_ROMAN.match(atual)
            and not RE_NUM_ITEM.match(atual)
            and not atual.startswith('"')
            and not atual.startswith('"')
        )

        if termina_minuscula and comeca_minuscula:
            resultado[-1] = anterior + " " + atual
        else:
            resultado.append(atual)

    return resultado


def _classificar_cabecalho(texto: str, fonte_tamanho: float, fonte_maior: float, eh_centralizado: bool) -> str | None:
    """Classifica se uma linha é cabeçalho e qual nível."""
    texto_limpo = texto.strip()
    if len(texto_limpo) > 120:
        return None

    if texto_limpo.startswith(("da ", "do ", "das ", "dos ", "de ", "e ")):
        return None

    if RE_CLAUSULA.match(texto_limpo):
        return "##"

    if RE_ROMAN.match(texto_limpo) and len(texto_limpo) < 80:
        return "##"

    if RE_SPECIAL_HEADERS.match(texto_limpo):
        return "##"

    if RE_SECTION_HEADER.match(texto_limpo) and len(texto_limpo) < 80:
        return "##"

    if (
        fonte_maior > 0
        and fonte_tamanho > fonte_maior * 1.15
        and len(texto_limpo) < 80
    ):
        if eh_centralizado:
            return "#"
        return "##"

    is_upper = bool(RE_UPPER_LINE.match(texto_limpo))
    if is_upper and len(texto_limpo) < 80:
        if eh_centralizado:
            return "#"
        return "###"

    return None


def _eh_lista(texto: str) -> tuple[bool, str]:
    """Verifica se a linha é um item de lista e retorna o formato."""
    texto_limpo = texto.strip()

    m = RE_NUM_ITEM.match(texto_limpo)
    if m:
        num = m.group(1)
        conteudo = m.group(2).strip()
        return True, f"{num}. {conteudo}"

    m = RE_LETTER_ITEM.match(texto_limpo)
    if m:
        letra = m.group(1).lower()
        conteudo = m.group(2).strip()
        return True, f"{letra}) {conteudo}"

    m = RE_PAREN_ITEM.match(texto_limpo)
    if m:
        num = m.group(1)
        conteudo = m.group(2).strip()
        return True, f"({num}) {conteudo}"

    if texto_limpo.startswith(("• ", "● ", "- ")):
        return True, texto_limpo

    return False, texto


def _eh_metadado(texto: str) -> bool:
    """Verifica se o texto é um campo de metadado (chave: valor)."""
    texto_limpo = texto.strip()
    return bool(re.match(
        r"^(Relator|Apelante|Apelado|Apelante|Recorrente|Recorrido|"
        r"Reclamante|Reclamado|Autor|Réu|Processo|Classe|"
        r"PARTE\s+(AUTORA|RÉDA|Ré)|"
        r"CONTRATANTE|CONTRATADO|"
        r"Data\s+da\s+Autuação|Valor\s+da\s+causa|"
        r"REGISTRO|DENOMINAÇÃO|CNPJ|CAPITAL\s+SOCIAL|SEDE|OBJETO\s+SOCIAL|"
        r"Tipo|Área|Endereço|CEP|"
        r"Nome|Nascimento|Profissão|"
        r"Serviço\s+de\s+Registro|Circunscrição|Matrícula|"
        r"INSCRIÇÃO|ALVARÁ|CONDOMÍNIO|CERTIDÃO|IPTU)\b",
        texto_limpo, re.IGNORECASE,
    ))


def _eh_inicio_item_lista(texto: str) -> bool:
    """Verifica se o texto é o início de um item de lista."""
    texto_limpo = texto.strip()
    if RE_NUM_ITEM.match(texto_limpo):
        return True
    if RE_LETTER_ITEM.match(texto_limpo):
        return True
    if RE_PAREN_ITEM.match(texto_limpo):
        return True
    if texto_limpo.startswith(("• ", "● ", "- ")):
        return True
    return False


def _mesclar_blocos_proximos(blocos: list[dict], gap_limite: float) -> list[dict]:
    """Mescla blocos adjacentes com gaps pequenos em um único bloco lógico."""
    if not blocos:
        return []

    blocosiltrados = [b for b in blocos if not _eh_numero_pagina(b["texto"].strip())]
    if not blocosiltrados:
        return []

    resultado = [blocosiltrados[0].copy()]

    for i in range(1, len(blocosiltrados)):
        atual = blocosiltrados[i]
        anterior = resultado[-1]

        if atual["texto"].strip() in ("", anterior["texto"].strip()):
            continue

        gap = atual["y0"] - anterior["y1"]

        eh_cabecalho_atual = _classificar_cabecalho(
            atual["texto"].strip(),
            atual["fonte_tamanho"],
            atual["fonte_tamanho"],
            atual["centralizado"],
        )
        eh_cabecalho_anterior = _classificar_cabecalho(
            anterior["texto"].strip(),
            anterior["fonte_tamanho"],
            anterior["fonte_tamanho"],
            anterior["centralizado"],
        )

        eh_lista_atual = _eh_lista(atual["texto"].strip())[0]
        eh_lista_anterior = _eh_lista(anterior["texto"].strip())[0]

        deve_mesclar = (
            gap < gap_limite
            and not eh_cabecalho_atual
            and not eh_cabecalho_anterior
            and not _eh_metadado(atual["texto"].strip())
            and not _eh_metadado(anterior["texto"].strip())
            and not _eh_inicio_item_lista(atual["texto"].strip())
        )

        if eh_lista_anterior and not eh_lista_atual:
            deve_mesclar = gap < gap_limite and not _eh_inicio_item_lista(atual["texto"].strip())

        if deve_mesclar:
            anterior["linhas"].extend(atual["linhas"])
            anterior["texto"] = anterior["texto"].strip() + " " + atual["texto"].strip()
            anterior["y1"] = atual["y1"]
            anterior["altura"] = anterior["y1"] - anterior["y0"]
            anterior["num_linhas"] = len(anterior["linhas"])
        else:
            resultado.append(atual.copy())

    return resultado


def _aplicar_heuristicas_blocos(blocos: list[dict]) -> str:
    """Aplica heurísticas de estrutura usando blocos com metadados."""
    if not blocos:
        return ""

    fonte_maior = max(b["fonte_tamanho"] for b in blocos) if blocos else 0

    alturas = [b["altura"] for b in blocos if b["altura"] > 0]
    mediana_altura = sorted(alturas)[len(alturas) // 2] if alturas else 15
    gap_pequeno = mediana_altura * 1.5
    gap_grande = mediana_altura * 2.5

    blocos_mesclados = _mesclar_blocos_proximos(blocos, gap_pequeno)

    linhas_saida = []
    prev_y1 = None
    prev_categoria = None

    for i, bloco in enumerate(blocos_mesclados):
        texto = bloco["texto"].strip()

        if not texto:
            continue

        if _eh_numero_pagina(texto):
            continue

        gap = bloco["y0"] - prev_y1 if prev_y1 is not None else gap_grande

        categoria = "paragrafo"
        saida = ""

        cabecalho = _classificar_cabecalho(
            texto, bloco["fonte_tamanho"], fonte_maior, bloco["centralizado"]
        )

        if cabecalho:
            categoria = "cabecalho"
            saida = f"\n{cabecalho} {texto}\n"
        else:
            eh_lista, texto_lista = _eh_lista(texto)
            if eh_lista:
                categoria = "lista"
                saida = texto_lista
            else:
                linhas_melhoradas = _mesclar_palavras_separadas(bloco["linhas"])
                saida = " ".join(linhas_melhoradas)
                saida = re.sub(r"\s+", " ", saida).strip()

        if gap >= gap_grande and i > 0:
            if linhas_saida and linhas_saida[-1] != "":
                linhas_saida.append("")

        elif gap >= gap_pequeno and i > 0:
            if prev_categoria == "cabecalho" or categoria == "cabecalho":
                if linhas_saida and linhas_saida[-1] != "":
                    linhas_saida.append("")

        linhas_saida.append(saida)

        prev_y1 = bloco["y1"]
        prev_categoria = categoria

    resultado = "\n".join(linhas_saida)
    resultado = re.sub(r"\n{3,}", "\n\n", resultado)
    resultado = re.sub(r"(\S) \n(\S)", r"\1\n\2", resultado)
    resultado = resultado.strip()

    return resultado


def _aplicar_heuristicas_markdown(texto: str) -> str:
    """Fallback: heurísticas baseadas em linhas quando blocos não disponíveis."""
    linhas = texto.split("\n")
    resultado = []
    prev_vazia = True

    for linha in linhas:
        stripped = linha.strip()

        if RE_EMPTY.match(stripped):
            resultado.append("")
            prev_vazia = True
            continue

        if RE_ONLY_NUM.match(stripped):
            resultado.append("")
            prev_vazia = True
            continue

        if _eh_numero_pagina(stripped):
            continue

        is_upper = bool(RE_UPPER_LINE.match(stripped))
        is_clausula = bool(RE_CLAUSULA.match(stripped))
        sub_match = RE_SUB_ITEM.match(linha)
        num_match = RE_NUM_ITEM.match(stripped)

        if is_clausula and len(stripped) < 80:
            resultado.append(f"\n## {stripped.title()}")
            prev_vazia = False
        elif is_upper and not prev_vazia and len(stripped) < 80:
            resultado.append(f"\n### {stripped.title()}")
            prev_vazia = False
        elif is_upper and prev_vazia and len(stripped) < 80:
            resultado.append(f"\n# {stripped.title()}")
            prev_vazia = False
        elif sub_match:
            num = sub_match.group(1)
            conteudo = sub_match.group(2).strip()
            resultado.append(f"- {num} {conteudo}")
            prev_vazia = False
        elif num_match:
            num = num_match.group(1)
            conteudo = num_match.group(2).strip()
            resultado.append(f"{num}. {conteudo}")
            prev_vazia = False
        else:
            resultado.append(linha)
            prev_vazia = False

    return "\n".join(resultado)


class PyMuPDFConnector:
    @property
    def name(self) -> str:
        return "PyMuPDF"

    @property
    def capabilities(self) -> set[Capability]:
        return {Capability.PDF, Capability.TEXT_EXTRACTION, Capability.MARKDOWN}

    def connect(self) -> bool:
        return True

    def process(self, file_path: Path, **kwargs) -> DocumentResult:
        start_time = time.time()

        pdf = fitz.open(str(file_path))
        pages_detected = len(pdf)
        pages_with_text = 0

        for pagina in pdf:
            if pagina.get_text().strip():
                pages_with_text += 1
        pdf.close()

        blocos = _extrair_blocos_pdf(str(file_path))

        if blocos:
            texto = _aplicar_heuristicas_blocos(blocos)
        else:
            texto = ""
            pdf = fitz.open(str(file_path))
            for pagina in pdf:
                texto += pagina.get_text()
            pdf.close()
            texto = _aplicar_heuristicas_markdown(texto)

        processing_time = time.time() - start_time

        lines = texto.count("\n") + (1 if texto and not texto.endswith("\n") else 0)
        words = len(texto.split()) if texto.strip() else 0

        metrics = ConversionMetrics(
            pages_detected=pages_detected,
            pages_processed=pages_with_text,
            characters_extracted=len(texto),
            lines=lines,
            words=words,
            processing_time=processing_time,
            method_used=self.name,
        )

        return DocumentResult(
            original_path=file_path,
            content=texto,
            metadata={"connector": self.name, "pages": pages_detected},
            metrics=metrics,
        )

    def can_process(self, file_path: Path) -> bool:
        return file_path.suffix.lower() == ".pdf"

    def disconnect(self) -> None:
        pass
