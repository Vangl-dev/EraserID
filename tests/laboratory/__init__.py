# Laboratório de Casos Reais — EraserID
# Epic 4 — Sprint 4.0.0

"""
Módulo de laboratório para avaliação de conversão PDF → Markdown.

Este módulo contém:
- Catálogo de documentos reais anonimizados
- Runner de benchmark comparativo entre engines
- Templates de relatório por documento
- Classificação de problemas

Uso:
    from tests.laboratory import load_catalog, run_benchmark
"""

from tests.laboratory.run_benchmark import load_catalog, run_benchmark, BenchmarkReport

__all__ = ["load_catalog", "run_benchmark", "BenchmarkReport"]
