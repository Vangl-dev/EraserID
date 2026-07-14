import time
import re
from pathlib import Path
from typing import Protocol, runtime_checkable

from src.benchmark.metrics import BenchmarkMetrics, BenchmarkResult


@runtime_checkable
class BenchmarkableEngine(Protocol):
    """Interface para engines que podem participar do benchmark."""

    @property
    def name(self) -> str: ...

    def process(self, file_path: Path, **kwargs) -> Any: ...

    def can_process(self, file_path: Path) -> bool: ...


class BenchmarkRunner:
    """Executa benchmark comparativo entre engines."""

    CATEGORIES = [
        "jucesp",
        "tj",
        "contratos",
        "peticoes",
        "matriculas",
        "digitalizados",
    ]

    def __init__(self, fixtures_dir: Path):
        self._fixtures_dir = fixtures_dir
        self._engines: list[BenchmarkableEngine] = []

    def register_engine(self, engine: BenchmarkableEngine) -> None:
        self._engines.append(engine)

    def discover_documents(self) -> dict[str, list[Path]]:
        """Descobre documentos organizados por categoria."""
        documents: dict[str, list[Path]] = {}

        for category in self.CATEGORIES:
            category_dir = self._fixtures_dir / category
            if category_dir.exists():
                docs = sorted(
                    f for f in category_dir.iterdir()
                    if f.is_file() and not f.name.startswith(".")
                )
                if docs:
                    documents[category] = docs

        return documents

    def run(self) -> list[BenchmarkResult]:
        """Executa o benchmark completo."""
        documents = self.discover_documents()
        results: list[BenchmarkResult] = []

        for engine in self._engines:
            result = self._run_engine(engine, documents)
            results.append(result)

        return results

    def _run_engine(
        self,
        engine: BenchmarkableEngine,
        documents: dict[str, list[Path]],
    ) -> BenchmarkResult:
        """Executa benchmark para um engine específico."""
        result = BenchmarkResult(engine_name=engine.name)

        for category, docs in documents.items():
            for doc_path in docs:
                metrics = self._run_single(engine, doc_path, category)
                result.metrics.append(metrics)

        return result

    def _run_single(
        self,
        engine: BenchmarkableEngine,
        file_path: Path,
        category: str,
    ) -> BenchmarkMetrics:
        """Executa benchmark para um único documento."""
        metrics = BenchmarkMetrics(
            engine_name=engine.name,
            document_path=file_path.name,
            document_category=category,
        )

        if not engine.can_process(file_path):
            metrics.success = False
            metrics.error_message = f"Engine cannot process {file_path.suffix}"
            return metrics

        try:
            engine.connect()
            start_time = time.time()
            result = engine.process(file_path)
            processing_time = time.time() - start_time

            content = result.content if hasattr(result, "content") else str(result)
            metrics.processing_time = processing_time
            metrics.characters_extracted = len(content)
            metrics.words = len(content.split()) if content.strip() else 0
            metrics.lines = content.count("\n") + (
                1 if content and not content.endswith("\n") else 0
            )

            if hasattr(result, "metrics") and result.metrics:
                metrics.pages_detected = result.metrics.pages_detected
                metrics.pages_processed = result.metrics.pages_processed

            metrics.titles_found = self._count_titles(content)
            metrics.tables_detected = self._count_tables(content)
            metrics.links_detected = self._count_links(content)
            metrics.images_detected = self._count_images(content)

            if content:
                non_empty_lines = len(
                    [l for l in content.split("\n") if l.strip()]
                )
                metrics.text_density = (
                    metrics.characters_extracted / non_empty_lines
                    if non_empty_lines > 0
                    else 0
                )

            engine.disconnect()

        except Exception as e:
            metrics.success = False
            metrics.error_message = str(e)

        return metrics

    def _count_titles(self, content: str) -> int:
        """Conta títulos no Markdown."""
        return len(re.findall(r"^#{1,6}\s+.+", content, re.MULTILINE))

    def _count_tables(self, content: str) -> int:
        """Conta tabelas no Markdown."""
        return len(re.findall(r"^\|.+\|$", content, re.MULTILINE)) // 3 if content else 0

    def _count_links(self, content: str) -> int:
        """Conta links no Markdown."""
        return len(re.findall(r"\[.+?\]\(.+?\)", content))

    def _count_images(self, content: str) -> int:
        """Conta imagens no Markdown."""
        return len(re.findall(r"!\[.*?\]\(.+?\)", content))
