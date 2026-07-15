#!/usr/bin/env python3
"""
Comparador de Engines — EraserID
Epic 4 — Sprint 4.1.0

Ferramenta interna para comparar resultados de diferentes Engines.
Uso apenas para desenvolvimento — não integrar à interface.

Uso:
    python scripts/compare_engines.py <documento.pdf> [--engines pymupdf,docling]
    python scripts/compare_engines.py tests/fixtures/pdf/jucesp/jucesp_simples.pdf
"""

import argparse
import difflib
import json
import re
import sys
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

# Adicionar o diretório raiz ao path para importar src
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


# ──────────────────────────────────────────────────────────────
# Data Classes
# ──────────────────────────────────────────────────────────────


@dataclass
class EngineMetrics:
    """Métricas de conversão de um engine."""

    engine_name: str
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
    datas_found: int = 0
    valores_found: int = 0
    artigos_found: int = 0
    error_message: str = ""
    content: str = ""


@dataclass
class ComparisonResult:
    """Resultado da comparação entre engines."""

    document_path: str
    document_name: str
    timestamp: str = ""
    engines: list[EngineMetrics] = field(default_factory=list)
    diff_summary: dict[str, Any] = field(default_factory=dict)


# ──────────────────────────────────────────────────────────────
# Analysis Functions
# ──────────────────────────────────────────────────────────────


def analyze_content(content: str) -> dict[str, int]:
    """Analisa o conteúdo extraído e retorna métricas."""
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
        "datas": len(re.findall(r"\b\d{2}/\d{2}/\d{4}\b", content))
        + len(re.findall(r"\d{1,2}\s+de\s+\w+\s+de\s+\d{4}", content)),
        "valores": len(re.findall(r"R\$\s*[\d.,]+", content)),
        "artigos": len(re.findall(r"\bArt\.?\s*\d+", content, re.IGNORECASE)),
    }


def compute_diff(content_a: str, content_b: str) -> dict[str, Any]:
    """Computa diferenças entre dois conteúdos."""
    lines_a = content_a.splitlines()
    lines_b = content_b.splitlines()

    differ = difflib.unified_diff(lines_a, lines_b, lineterm="")
    diff_lines = list(differ)

    added = sum(1 for line in diff_lines if line.startswith("+"))
    removed = sum(1 for line in diff_lines if line.startswith("-"))

    total_lines = max(len(lines_a), len(lines_b), 1)
    diff_percentage = ((added + removed) / total_lines) * 100

    return {
        "total_lines_a": len(lines_a),
        "total_lines_b": len(lines_b),
        "lines_added": added,
        "lines_removed": removed,
        "diff_percentage": round(diff_percentage, 2),
        "is_identical": content_a == content_b,
    }


# ──────────────────────────────────────────────────────────────
# Engine Loading
# ──────────────────────────────────────────────────────────────


def load_engines(engine_names: list[str] | None = None) -> list[Any]:
    """Carrega engines disponíveis."""
    available_engines: dict[str, type] = {}

    try:
        from src.engines.pymupdf_engine import PyMuPDFEngine

        available_engines["pymupdf"] = PyMuPDFEngine
    except ImportError:
        pass

    try:
        from src.engines.markitdown_engine import MarkItDownEngine

        available_engines["markitdown"] = MarkItDownEngine
    except ImportError:
        pass

    try:
        from src.engines.docling_engine import DoclingEngine

        available_engines["docling"] = DoclingEngine
    except ImportError:
        pass

    try:
        from src.engines.mineru_engine import MinerUEngine

        available_engines["mineru"] = MinerUEngine
    except ImportError:
        pass

    try:
        from src.engines.ocr_engine import OCREngine

        available_engines["ocr"] = OCREngine
    except ImportError:
        pass

    if engine_names:
        selected = []
        for name in engine_names:
            name_lower = name.lower().strip()
            if name_lower in available_engines:
                selected.append(available_engines[name_lower]())
            else:
                print(
                    f"⚠ Engine '{name}' não encontrada. Disponíveis: {list(available_engines.keys())}"
                )
        return selected

    return [cls() for cls in available_engines.values()]


# ──────────────────────────────────────────────────────────────
# Conversion
# ──────────────────────────────────────────────────────────────


def run_engine(engine: Any, pdf_path: Path) -> EngineMetrics:
    """Executa um engine em um documento."""
    metrics = EngineMetrics(engine_name=engine.name, success=False)

    can_process = False
    if hasattr(engine, "can_process"):
        can_process = engine.can_process(pdf_path)
    elif hasattr(engine, "can_convert"):
        can_process = engine.can_convert(pdf_path)

    if not can_process:
        metrics.error_message = f"Engine não suporta {pdf_path.suffix}"
        return metrics

    try:
        if hasattr(engine, "connect"):
            engine.connect()

        start_time = time.time()

        if hasattr(engine, "process"):
            result = engine.process(pdf_path)
        else:
            result = engine.convert(pdf_path)

        processing_time = time.time() - start_time

        content = result.content if hasattr(result, "content") else str(result)
        analyzed = analyze_content(content)

        metrics.success = True
        metrics.processing_time = processing_time
        metrics.characters = analyzed["characters"]
        metrics.words = analyzed["words"]
        metrics.lines = analyzed["lines"]
        metrics.tables_detected = analyzed["tables"]
        metrics.titles_found = analyzed["titles"]
        metrics.processos_found = analyzed["processos"]
        metrics.cpfs_found = analyzed["cpfs"]
        metrics.cnpjs_found = analyzed["cnpjs"]
        metrics.datas_found = analyzed["datas"]
        metrics.valores_found = analyzed["valores"]
        metrics.artigos_found = analyzed["artigos"]
        metrics.content = content

        if hasattr(engine, "disconnect"):
            engine.disconnect()

    except Exception as e:
        metrics.error_message = str(e)

    return metrics


# ──────────────────────────────────────────────────────────────
# Report Generation
# ──────────────────────────────────────────────────────────────


def generate_markdown_report(result: ComparisonResult) -> str:
    """Gera relatório Markdown da comparação."""
    lines = [
        "# Comparação de Engines",
        "",
        f"**Documento:** `{result.document_name}`",
        f"**Data:** {result.timestamp}",
        "",
        "---",
        "",
        "## Resumo",
        "",
        "| Engine | Sucesso | Tempo | Caracteres | Palavras |",
        "|--------|---------|-------|------------|----------|",
    ]

    for engine in result.engines:
        status = "✓" if engine.success else "✗"
        time_str = f"{engine.processing_time:.3f}s" if engine.success else "ERRO"
        chars = f"{engine.characters:,}" if engine.success else "-"
        words = f"{engine.words:,}" if engine.success else "-"
        lines.append(
            f"| {engine.engine_name} | {status} | {time_str} | {chars} | {words} |"
        )

    lines.extend(["", "## Métricas Jurídicas", ""])

    lines.append("| Engine | Processos | CPFs | CNPJs | Artigos | Datas | Valores |")
    lines.append("|--------|-----------|------|-------|---------|-------|---------|")

    for engine in result.engines:
        if engine.success:
            lines.append(
                f"| {engine.engine_name} | {engine.processos_found} | "
                f"{engine.cpfs_found} | {engine.cnpjs_found} | "
                f"{engine.artigos_found} | {engine.datas_found} | "
                f"{engine.valores_found} |"
            )
        else:
            lines.append(f"| {engine.engine_name} | - | - | - | - | - | - |")

    lines.extend(["", "## Estrutura", ""])

    lines.append("| Engine | Títulos | Tabelas | Linhas |")
    lines.append("|--------|---------|---------|--------|")

    for engine in result.engines:
        if engine.success:
            lines.append(
                f"| {engine.engine_name} | {engine.titles_found} | "
                f"{engine.tables_detected} | {engine.lines} |"
            )
        else:
            lines.append(f"| {engine.engine_name} | - | - | - |")

    # Diferenças
    successful_engines = [e for e in result.engines if e.success]
    if len(successful_engines) >= 2:
        lines.extend(["", "## Diferenças entre Engines", ""])

        for i, eng_a in enumerate(successful_engines):
            for eng_b in successful_engines[i + 1 :]:
                diff = result.diff_summary.get(
                    f"{eng_a.engine_name}_vs_{eng_b.engine_name}", {}
                )
                if diff:
                    lines.append(f"### {eng_a.engine_name} vs {eng_b.engine_name}")
                    lines.append("")
                    lines.append(f"- Linhas A: {diff.get('total_lines_a', 0)}")
                    lines.append(f"- Linhas B: {diff.get('total_lines_b', 0)}")
                    lines.append(f"- Linhas adicionadas: {diff.get('lines_added', 0)}")
                    lines.append(f"- Linhas removidas: {diff.get('lines_removed', 0)}")
                    lines.append(
                        f"- Percentual de diferença: {diff.get('diff_percentage', 0)}%"
                    )
                    lines.append(
                        f"- Idênticos: {'Sim' if diff.get('is_identical') else 'Não'}"
                    )
                    lines.append("")

    # Erros
    failed_engines = [e for e in result.engines if not e.success]
    if failed_engines:
        lines.extend(["", "## Erros", ""])
        for engine in failed_engines:
            lines.append(f"- **{engine.engine_name}:** {engine.error_message}")

    lines.extend(["", "---", "", "*Gerado por scripts/compare_engines.py*"])

    return "\n".join(lines)


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(
        description="Comparador de Engines do EraserID",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python scripts/compare_engines.py doc.pdf
  python scripts/compare_engines.py doc.pdf --engines pymupdf,docling
  python scripts/compare_engines.py doc.pdf --output my_comparison/
        """,
    )
    parser.add_argument("document", help="Caminho do PDF para comparar")
    parser.add_argument(
        "--engines",
        help="Engines separadas por vírgula (padrão: todas disponíveis)",
    )
    parser.add_argument(
        "--output",
        help="Diretório de saída (padrão: comparison/<nome_documento>/)",
    )

    args = parser.parse_args()

    pdf_path = Path(args.document)
    if not pdf_path.exists():
        print(f"✗ Arquivo não encontrado: {pdf_path}")
        sys.exit(1)

    if not pdf_path.suffix.lower() == ".pdf":
        print(f"✗ Arquivo não é PDF: {pdf_path}")
        sys.exit(1)

    # Carregar engines
    engine_names = args.engines.split(",") if args.engines else None
    engines = load_engines(engine_names)

    if not engines:
        print("✗ Nenhum engine disponível.")
        sys.exit(1)

    print(f"\n{'=' * 60}")
    print("COMPARADOR DE ENGINES — EraserID")
    print(f"{'=' * 60}")
    print(f"Documento: {pdf_path.name}")
    print(f"Engines: {', '.join(e.name for e in engines)}")
    print(f"{'=' * 60}\n")

    # Executar engines
    results: list[EngineMetrics] = []
    for engine in engines:
        print(f"▶ {engine.name} ... ", end="", flush=True)
        metrics = run_engine(engine, pdf_path)
        results.append(metrics)

        if metrics.success:
            print(f"✓ {metrics.processing_time:.3f}s ({metrics.characters:,} chars)")
        else:
            print(f"✗ {metrics.error_message}")

    # Calcular diferenças
    diff_summary: dict[str, Any] = {}
    successful = [r for r in results if r.success]

    for i, eng_a in enumerate(successful):
        for eng_b in successful[i + 1 :]:
            key = f"{eng_a.engine_name}_vs_{eng_b.engine_name}"
            diff_summary[key] = compute_diff(eng_a.content, eng_b.content)

    # Criar resultado
    from datetime import datetime, timezone

    comparison = ComparisonResult(
        document_path=str(pdf_path),
        document_name=pdf_path.name,
        timestamp=datetime.now(timezone.utc).isoformat(),
        engines=results,
        diff_summary=diff_summary,
    )

    # Criar diretório de saída
    if args.output:
        output_dir = Path(args.output)
    else:
        output_dir = Path("comparison") / pdf_path.stem

    output_dir.mkdir(parents=True, exist_ok=True)

    # Salvar Markdown de cada engine
    for metrics in results:
        if metrics.success:
            md_path = output_dir / f"{metrics.engine_name.lower()}.md"
            md_path.write_text(metrics.content, encoding="utf-8")
            print(f"\n✓ {md_path}")

    # Salvar relatório JSON
    json_path = output_dir / "benchmark.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(asdict(comparison), f, ensure_ascii=False, indent=2)
    print(f"✓ {json_path}")

    # Salvar relatório Markdown
    report_md = generate_markdown_report(comparison)
    report_path = output_dir / "REPORT.md"
    report_path.write_text(report_md, encoding="utf-8")
    print(f"✓ {report_path}")

    # Exibir resumo
    print(f"\n{'=' * 60}")
    print("RESUMO")
    print(f"{'=' * 60}")

    for metrics in results:
        if metrics.success:
            print(
                f"  {metrics.engine_name}: {metrics.characters:,} chars, "
                f"{metrics.words:,} palavras, {metrics.processing_time:.3f}s"
            )
        else:
            print(f"  {metrics.engine_name}: ERRO - {metrics.error_message}")

    if diff_summary:
        print("\nDiferenças:")
        for key, diff in diff_summary.items():
            print(f"  {key}: {diff['diff_percentage']}% de diferença")

    print(f"\n✓ Relatórios salvos em: {output_dir}/")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
