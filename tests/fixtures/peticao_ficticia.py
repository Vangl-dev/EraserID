"""Petição FICTÍCIA em PDF, com duas colunas e tabela, para testes de tarja.

Todos os nomes, documentos e endereços são inventados. ``GABARITO`` lista os
dados pessoais plantados, para conferir que nenhum sobra depois da tarja.
"""

from pathlib import Path

import fitz

GABARITO = [
    "MARIANA SOUZA FERREIRA", "ROBERTO ALVES CAMARGO",
    "Helena Duarte Ribeiro", "Paulo Henrique Matos",
    "123.456.789-09", "987.654.321-00", "12.345.678/0001-95", "23.456.789-1",
    "mariana.ferreira@exemplo.com.br", "roberto.camargo@exemplo.com.br",
    "(11) 98765-4321", "(11) 3456-7890",
    "Rua das Acácias, 245", "Avenida Brigadeiro Faria, 1500",
    "04567-120", "01452-000", "45678-9", "OAB/SP 123.456", "Camargo Distribuidora",
]

# Conteúdo jurídico que a tarja não pode apagar.
PRESERVAR = [
    "art. 389 do Código Civil", "Lei nº 10.406/2002", "R$ 48.750,00",
    "contrato de fornecimento de mercadorias", "deixou de pagar as parcelas",
    "EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO", "DEMONSTRATIVO DO DÉBITO",
    "1012345-67.2025.8.26.0100",  # número do processo (DECISION-016)
]

CSS = """
* { font-family: sans-serif; }
body { font-size: 9.5pt; line-height: 1.35; }
h1 { font-size: 13pt; text-align: center; margin-bottom: 4pt; }
h2 { font-size: 10.5pt; margin-top: 8pt; margin-bottom: 3pt; }
p { text-align: justify; margin-bottom: 5pt; }
table { border-collapse: collapse; width: 100%; margin-top: 4pt; }
th, td { border: 0.6pt solid #444; padding: 2pt 3pt; font-size: 8.5pt; }
.centro { text-align: center; font-size: 8.5pt; }
"""

CABECALHO = """
<h1>EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO</h1>
<p class="centro">Processo nº 1012345-67.2025.8.26.0100 — Ação de Cobrança</p>
"""

CORPO = """
<h2>I. DAS PARTES</h2>
<p>Requerente: MARIANA SOUZA FERREIRA, brasileira, casada, empresária,
portadora do RG 23.456.789-1 e inscrita no CPF sob o nº 123.456.789-09,
residente na Rua das Acácias, 245, Jardim Paulista, São Paulo/SP,
CEP 04567-120, e-mail mariana.ferreira@exemplo.com.br, telefone
(11) 98765-4321.</p>
<p>Requerido: ROBERTO ALVES CAMARGO, brasileiro, divorciado, comerciante,
inscrito no CPF sob o nº 987.654.321-00, sócio-administrador da empresa
Camargo Distribuidora Ltda., CNPJ 12.345.678/0001-95, com sede na
Avenida Brigadeiro Faria, 1500, Bela Vista, São Paulo/SP, CEP 01452-000,
e-mail roberto.camargo@exemplo.com.br, telefone (11) 3456-7890.</p>
<h2>II. DOS FATOS</h2>
<p>Em março de 2024, a Requerente celebrou com o Requerido contrato de
fornecimento de mercadorias, com pagamento em parcelas mensais. Conforme
o art. 389 do Código Civil, o devedor responde por perdas e danos em caso
de inadimplemento. O Requerido deixou de pagar as parcelas descritas na
tabela abaixo, apesar de notificado extrajudicialmente pela Dra. Helena
Duarte Ribeiro, advogada da Requerente.</p>
<p>Os depósitos realizados pela Requerente foram feitos na conta corrente
45678-9, agência 0001, conforme comprovantes anexos. A Testemunha:
Paulo Henrique Matos presenciou a entrega das mercadorias.</p>
<h2>III. DO DIREITO</h2>
<p>Nos termos da Lei nº 10.406/2002 e do entendimento consolidado do STJ,
o inadimplemento contratual autoriza a cobrança do valor principal,
acrescido de correção monetária e juros de mora de 1% ao mês.</p>
<h2>IV. DOS PEDIDOS</h2>
<p>Diante do exposto, requer a citação do Requerido e a procedência do
pedido, com a condenação ao pagamento de R$ 48.750,00, acrescido dos
encargos legais, custas processuais e honorários advocatícios.</p>
"""

LINHAS = "".join(
    f"<tr><td>0{n}/06</td><td>10/0{n + 3}/2024</td><td>ROBERTO ALVES CAMARGO</td>"
    "<td>987.654.321-00</td><td>8.125,00</td></tr>"
    for n in range(1, 7)
)
TABELA = f"""
<h2>V. DEMONSTRATIVO DO DÉBITO</h2>
<table>
<tr><th>Parcela</th><th>Vencimento</th><th>Devedor</th><th>CPF</th><th>Valor (R$)</th></tr>
{LINHAS}
</table>
<p>Termos em que pede deferimento.</p>
<p class="centro">Dra. Helena Duarte Ribeiro<br>OAB/SP 123.456</p>
"""


def build(path: Path) -> Path:
    """Gera a petição em ``path`` (página 1 em duas colunas, página 2 com tabela)."""
    width, height, margin, gap = 595, 842, 40, 18
    page_rect = fitz.Rect(0, 0, width, height)
    draft = path.with_suffix(".rascunho.pdf")
    writer = fitz.DocumentWriter(str(draft))

    device = writer.begin_page(page_rect)
    header = fitz.Story(html=CABECALHO, user_css=CSS)
    _, filled = header.place(fitz.Rect(margin, margin, width - margin, 140))
    header.draw(device)
    top = fitz.Rect(filled).y1 + 8
    column = (width - 2 * margin - gap) / 2
    body = fitz.Story(html=CORPO, user_css=CSS)
    for rect in (fitz.Rect(margin, top, margin + column, height - margin),
                 fitz.Rect(margin + column + gap, top, width - margin, height - margin)):
        more, _ = body.place(rect)
        body.draw(device)
        if not more:
            break
    writer.end_page()

    device = writer.begin_page(page_rect)
    table = fitz.Story(html=TABELA, user_css=CSS)
    table.place(fitz.Rect(margin, margin, width - margin, height - margin))
    table.draw(device)
    writer.end_page()
    writer.close()

    with fitz.open(draft) as doc:
        doc.set_metadata({"author": "Helena Duarte Ribeiro",
                          "title": "Cobrança - Mariana Souza Ferreira x Roberto Alves Camargo"})
        doc.save(path)
    draft.unlink()
    return path
