import time
import re
from pathlib import Path
from typing import Protocol, runtime_checkable, Any

from src.benchmark.metrics import BenchmarkMetrics, BenchmarkResult


@runtime_checkable
class BenchmarkableEngine(Protocol):
    """Interface para engines que podem participar do benchmark."""

    @property
    def name(self) -> str: ...

    def process(self, file_path: Path, **kwargs) -> Any: ...

    def can_process(self, file_path: Path) -> bool: ...

    def connect(self) -> bool: ...

    def disconnect(self) -> None: ...


class BenchmarkRunner:
    """Executa benchmark comparativo entre engines usando PDFs."""

    CATEGORIES = [
        "jucesp",
        "tj",
        "contratos",
        "peticoes",
        "matriculas",
    ]

    def __init__(self, fixtures_dir: Path):
        self._fixtures_dir = fixtures_dir
        self._engines: list[BenchmarkableEngine] = []

    def register_engine(self, engine: BenchmarkableEngine) -> None:
        self._engines.append(engine)

    def discover_documents(self) -> dict[str, list[Path]]:
        """Descobre documentos PDF organizados por categoria."""
        documents: dict[str, list[Path]] = {}

        for category in self.CATEGORIES:
            category_dir = self._fixtures_dir / category
            if category_dir.exists():
                docs = sorted(
                    f for f in category_dir.iterdir()
                    if f.is_file() and f.suffix.lower() == ".pdf"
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

            metrics.processos_found = self._count_processos(content)
            metrics.cpfs_found = self._count_cpfs(content)
            metrics.cnpjs_found = self._count_cnpjs(content)
            metrics.artigos_found = self._count_artigos(content)
            metrics.datas_found = self._count_datas(content)
            metrics.valores_found = self._count_valores(content)

            if content:
                non_empty_lines = len(
                    [line for line in content.split("\n") if line.strip()]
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
        rows = len(re.findall(r"^\|.+\|$", content, re.MULTILINE))
        return rows // 3 if rows >= 3 else 0

    def _count_links(self, content: str) -> int:
        """Conta links no Markdown."""
        return len(re.findall(r"\[.+?\]\(.+?\)", content))

    def _count_images(self, content: str) -> int:
        """Conta imagens no Markdown."""
        return len(re.findall(r"!\[.*?\]\(.+?\)", content))

    def _count_processos(self, content: str) -> int:
        """Conta números de processo (CNJ)."""
        return len(re.findall(
            r"\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}", content
        ))

    def _count_cpfs(self, content: str) -> int:
        """Conta CPFs."""
        return len(re.findall(
            r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", content
        ))

    def _count_cnpjs(self, content: str) -> int:
        """Conta CNPJs."""
        return len(re.findall(
            r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b", content
        ))

    def _count_artigos(self, content: str) -> int:
        """Conta referências a artigos (Art. X)."""
        return len(re.findall(r"\bArt\.?\s*\d+", content, re.IGNORECASE))

    def _count_datas(self, content: str) -> int:
        """Conta datas no formato DD/MM/AAAA ou DD de Mês de AAAA."""
        ddmmyyyy = len(re.findall(
            r"\b\d{2}/\d{2}/\d{4}\b", content
        ))
        extenso = len(re.findall(
            r"\d{1,2}\s+de\s+\w+\s+de\s+\d{4}", content
        ))
        return ddmmyyyy + extenso

    def _count_valores(self, content: str) -> int:
        """Conta valores monetários (R$ X.XXX,XX)."""
        return len(re.findall(
            r"R\$\s*[\d.,]+", content
        ))
