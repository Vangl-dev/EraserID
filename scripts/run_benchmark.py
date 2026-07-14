#!/usr/bin/env python3
"""Script para executar o benchmark de conversão com PDFs."""

from pathlib import Path

from src.benchmark.runner import BenchmarkRunner
from src.benchmark.report import BenchmarkReport
from src.connectors.local.pymupdf_connector import PyMuPDFConnector
from src.connectors.local.markitdown_connector import MarkItDownConnector


def main():
    fixtures_dir = Path("tests/fixtures/pdf")

    runner = BenchmarkRunner(fixtures_dir)

    runner.register_engine(PyMuPDFConnector())
    runner.register_engine(MarkItDownConnector())

    try:
        from src.engines.docling_engine import DoclingEngine
        docling = DoclingEngine()
        if docling.connect():
            runner.register_engine(docling)
            print("Docling registrado com sucesso")
        else:
            print("Docling não disponível")
    except ImportError:
        print("Docling não instalado")

    print("Executando benchmark com PDFs...")
    results = runner.run()

    report = BenchmarkReport(results)
    output_path = Path("docs/BENCHMARK.md")
    report.save(output_path)

    print(f"Relatório gerado: {output_path}")

    for result in results:
        print(f"\n{result.engine_name}:")
        print(f"  Documentos: {result.total_documents}")
        print(f"  Sucesso: {result.successful_documents}")
        print(f"  Tempo médio: {result.avg_processing_time:.3f}s")
        print(f"  Total caracteres: {result.total_characters:,}")
        print(f"  Processos: {result.total_processos}")
        print(f"  CPFs: {result.total_cpfs}")
        print(f"  CNPJs: {result.total_cnpjs}")


if __name__ == "__main__":
    main()
