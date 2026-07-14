#!/usr/bin/env python3
"""Gera PDFs de teste a partir dos documentos TXT existentes."""

from pathlib import Path
from fpdf import FPDF


def text_to_pdf(txt_path: Path, pdf_path: Path) -> None:
    """Converte um arquivo TXT para PDF."""
    content = txt_path.read_text(encoding="utf-8")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", size=11)

    for line in content.split("\n"):
        if line.strip():
            pdf.cell(0, 7, txt=line, ln=True)
        else:
            pdf.ln(7)

    pdf.output(str(pdf_path))


def main():
    fixtures_dir = Path("tests/fixtures/real_documents")
    pdf_dir = Path("tests/fixtures/pdf")

    categories = ["jucesp", "tj", "contratos", "peticoes", "matriculas"]

    for category in categories:
        src_dir = fixtures_dir / category
        dst_dir = pdf_dir / category
        dst_dir.mkdir(parents=True, exist_ok=True)

        if not src_dir.exists():
            continue

        for txt_file in src_dir.glob("*.txt"):
            pdf_file = dst_dir / f"{txt_file.stem}.pdf"
            print(f"Gerando: {pdf_file}")
            text_to_pdf(txt_file, pdf_file)

    print("PDFs gerados com sucesso!")


if __name__ == "__main__":
    main()
