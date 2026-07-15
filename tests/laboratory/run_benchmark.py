#!/usr/bin/env python3
"""
Laboratório de Casos Reais — Benchmark Runner
Epic 4 — Sprint 4.0.0

Executa benchmark comparativo entre engines disponíveis
utilizando os documentos do catálogo.

Uso:
    python -m tests.laboratory.run_benchmark
"""

import json
import time
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Any

import yaml

# ──────────────────────────────────────────────────────────────
# Data Classes
# ──────────────────────────────────────────────────────────────


@dataclass
class MinQuality:
    """Métricas mínimas aceitáveis para um documento."""

    processos_cnj: int = 0
    cpfs: int = 0
    cnpjs: int = 0
    artigos: int = 0
    datas: int = 0
    valores: int = 0
    structure: str = ""


@dataclass
class DocumentInfo:
    """Metadados de um documento do catálogo."""

    id: str
    filename: str
    category: str
    tier: str
    source: str
    type: str
    pages: int
    has_tables: bool
    has_multi_columns: bool
    is_digital_pdf: bool
    is_scanned_pdf: bool
    difficulty: str = "medium"
    inclusion_reason: str = ""
    expected_engine: str = "PyMuPDF"
    min_quality: dict[str, Any] | None = None
    notes: str = ""


@dataclass
class EngineResult:
    """Resultado da conversão de um documento por um engine."""

    engine_name: str
    document_id: str
    document_path: str
    success: bool
    processing_time: float = 0.0
    characters: int = 0
    words: int = 0
    lines: int = 0
    tables_detected: int = 0
    titles_found: int = 0
    processos_found: int = 0
    cpfs_found: int = 0
    cnpjs_found: int = 0
    error_message: str = ""
    output_preview: str = ""


@dataclass
class BenchmarkReport:
    """Relatório consolidado do benchmark."""

    timestamp: str = ""
    total_documents: int = 0
    engines_tested: int = 0
    results: list[EngineResult] = field(default_factory=list)
    summary: dict[str, Any] = field(default_factory=dict)


# ──────────────────────────────────────────────────────────────
# Benchmark Functions
# ──────────────────────────────────────────────────────────────


def load_catalog(catalog_path: Path) -> list[DocumentInfo]:
    """Carrega o catálogo de documentos."""
    with open(catalog_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    documents = []
    for doc in data.get("documents", []):
        # Handle min_quality as nested dict
        min_quality = doc.pop("min_quality", None)
        doc_info = DocumentInfo(**doc)
        doc_info.min_quality = min_quality
        documents.append(doc_info)

    return documents


def discover_pdf_files(laboratory_dir: Path) -> dict[str, list[Path]]:
    """Descobre PDFs reais no diretório do laboratório."""
    pdfs: dict[str, list[Path]] = {}

    for category_dir in laboratory_dir.iterdir():
        if category_dir.is_dir() and not category_dir.name.startswith("_"):
            category_pdfs = sorted(category_dir.glob("*.pdf"))
            if category_pdfs:
                pdfs[category_dir.name] = category_pdfs

    return pdfs


def count_pattern(text: str, pattern: str) -> int:
    """Conta ocorrências de um padrão regex no texto."""
    import re

    return len(re.findall(pattern, text))


def analyze_content(content: str) -> dict[str, int]:
    """Analisa o conteúdo extraído e retorna métricas."""
    import re

    return {
        "characters": len(content),
        "words": len(content.split()) if content.strip() else 0,
        "lines": content.count("\n")
        + (1 if content and not content.endswith("\n") else 0),
        "tables": len(re.findall(r"^\|.+\|$", content, re.MULTILINE)) // 3,
        "titles": len(re.findall(r"^#{1,6}\s+.+", content, re.MULTILINE)),
        "processos": len(re.findall(r"\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}", content)),
        "cpfs": len(re.findall(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", content)),
        "cnpjs": len(
            re.findall(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b", content)
        ),
    }


def run_engine_on_document(
    engine: Any,
    pdf_path: Path,
    document_id: str,
) -> EngineResult:
    """Executa um engine em um único documento."""
    result = EngineResult(
        engine_name=engine.name,
        document_id=document_id,
        document_path=str(pdf_path),
        success=False,
    )

    if not engine.can_convert(pdf_path) and not engine.can_process(pdf_path):
        result.error_message = f"Engine {engine.name} não suporta {pdf_path.suffix}"
        return result

    try:
        engine.connect()
        start_time = time.time()

        if hasattr(engine, "process"):
            doc_result = engine.process(pdf_path)
        else:
            doc_result = engine.convert(pdf_path)

        processing_time = time.time() - start_time

        content = (
            doc_result.content if hasattr(doc_result, "content") else str(doc_result)
        )
        metrics = analyze_content(content)

        result.success = True
        result.processing_time = processing_time
        result.characters = metrics["characters"]
        result.words = metrics["words"]
        result.lines = metrics["lines"]
        result.tables_detected = metrics["tables"]
        result.titles_found = metrics["titles"]
        result.processos_found = metrics["processos"]
        result.cpfs_found = metrics["cpfs"]
        result.cnpjs_found = metrics["cnpjs"]
        result.output_preview = content[:500] if content else ""

        engine.disconnect()

    except Exception as e:
        result.error_message = str(e)

    return result


def run_benchmark(
    laboratory_dir: Path,
    engines: list[Any],
) -> BenchmarkReport:
    """Executa o benchmark completo."""
    from datetime import datetime, timezone

    report = BenchmarkReport(
        timestamp=datetime.now(timezone.utc).isoformat(),
        engines_tested=len(engines),
    )

    pdfs_by_category = discover_pdf_files(laboratory_dir)

    if not pdfs_by_category:
        print("⚠ Nenhum PDF encontrado no diretório do laboratório.")
        print(f"  Diretório: {laboratory_dir}")
        return report

    total_docs = sum(len(docs) for docs in pdfs_by_category.values())
    report.total_documents = total_docs

    print(f"\n{'=' * 60}")
    print("LABORATÓRIO DE CASOS REAIS — BENCHMARK")
    print(f"{'=' * 60}")
    print(f"Documentos: {total_docs}")
    print(f"Engines: {len(engines)}")
    print(f"Categorias: {', '.join(pdfs_by_category.keys())}")
    print(f"{'=' * 60}\n")

    for engine in engines:
        print(f"\n▶ Engine: {engine.name}")
        print(f"  {'─' * 40}")

        for category, pdfs in pdfs_by_category.items():
            for pdf_path in pdfs:
                document_id = pdf_path.stem
                print(f"  → {category}/{pdf_path.name} ... ", end="", flush=True)

                result = run_engine_on_document(engine, pdf_path, document_id)
                report.results.append(result)

                if result.success:
                    print(
                        f"✓ {result.processing_time:.2f}s ({result.characters} chars)"
                    )
                else:
                    print(f"✗ {result.error_message}")

    # Gerar resumo
    report.summary = _generate_summary(report)

    return report


def _generate_summary(report: BenchmarkReport) -> dict[str, Any]:
    """Gera resumo consolidado do benchmark."""
    summary: dict[str, Any] = {
        "total_results": len(report.results),
        "successful": sum(1 for r in report.results if r.success),
        "failed": sum(1 for r in report.results if not r.success),
        "by_engine": {},
        "by_category": {},
    }

    for result in report.results:
        engine = result.engine_name
        category = (
            result.document_path.split("/")[-2]
            if "/" in result.document_path
            else "unknown"
        )

        if engine not in summary["by_engine"]:
            summary["by_engine"][engine] = {
                "total": 0,
                "successful": 0,
                "avg_time": 0.0,
                "total_chars": 0,
            }

        summary["by_engine"][engine]["total"] += 1
        if result.success:
            summary["by_engine"][engine]["successful"] += 1
            summary["by_engine"][engine]["total_chars"] += result.characters

        if category not in summary["by_category"]:
            summary["by_category"][category] = {"total": 0, "successful": 0}

        summary["by_category"][category]["total"] += 1
        if result.success:
            summary["by_category"][category]["successful"] += 1

    # Calcular médias
    for engine_data in summary["by_engine"].values():
        if engine_data["successful"] > 0:
            engine_data["avg_time"] = round(
                sum(
                    r.processing_time
                    for r in report.results
                    if r.engine_name == engine_data.get("name") and r.success
                )
                / engine_data["successful"],
                4,
            )

    return summary


def save_report(report: BenchmarkReport, output_path: Path) -> None:
    """Salva o relatório em JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(asdict(report), f, ensure_ascii=False, indent=2)

    print(f"\n✓ Relatório salvo em: {output_path}")


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────


def main():
    """Ponto de entrada principal."""
    project_root = Path(__file__).parent.parent.parent
    laboratory_dir = Path(__file__).parent
    output_dir = project_root / "docs" / "laboratory"

    # Carregar engines disponíveis
    engines = []

    try:
        from src.engines.pymupdf_engine import PyMuPDFEngine

        engines.append(PyMuPDFEngine())
    except ImportError:
        print("⚠ PyMuPDFEngine não disponível")

    try:
        from src.engines.markitdown_engine import MarkItDownEngine

        engines.append(MarkItDownEngine())
    except ImportError:
        print("⚠ MarkItDownEngine não disponível")

    if not engines:
        print("✗ Nenhum engine disponível para benchmark.")
        return

    # Executar benchmark
    report = run_benchmark(laboratory_dir, engines)

    # Salvar relatório
    output_file = output_dir / "benchmark_results.json"
    save_report(report, output_file)

    # Exibir resumo
    print(f"\n{'=' * 60}")
    print("RESUMO DO BENCHMARK")
    print(f"{'=' * 60}")
    print(f"Total de testes: {report.summary.get('total_results', 0)}")
    print(f"Sucessos: {report.summary.get('successful', 0)}")
    print(f"Falhas: {report.summary.get('failed', 0)}")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
