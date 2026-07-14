import pytest
from pathlib import Path

from src.benchmark.metrics import BenchmarkMetrics, BenchmarkResult
from src.benchmark.runner import BenchmarkRunner
from src.benchmark.report import BenchmarkReport


class TestBenchmarkMetrics:
    def test_create_metrics(self):
        metrics = BenchmarkMetrics(
            engine_name="TestEngine",
            document_path="test.pdf",
            document_category="contratos",
        )
        assert metrics.engine_name == "TestEngine"
        assert metrics.success is True

    def test_to_dict(self):
        metrics = BenchmarkMetrics(
            engine_name="TestEngine",
            document_path="test.pdf",
            document_category="contratos",
            processing_time=1.5,
            characters_extracted=1000,
            words=200,
            processos_found=2,
            cpfs_found=3,
            cnpjs_found=1,
        )
        d = metrics.to_dict()
        assert d["engine"] == "TestEngine"
        assert d["characters"] == 1000
        assert d["words"] == 200
        assert d["processos"] == 2
        assert d["cpfs"] == 3
        assert d["cnpjs"] == 1


class TestBenchmarkResult:
    def test_create_result(self):
        result = BenchmarkResult(engine_name="TestEngine")
        assert result.total_documents == 0
        assert result.avg_processing_time == 0.0

    def test_with_metrics(self):
        result = BenchmarkResult(
            engine_name="TestEngine",
            metrics=[
                BenchmarkMetrics(
                    engine_name="TestEngine",
                    document_path="test1.pdf",
                    document_category="contratos",
                    processing_time=1.0,
                    characters_extracted=500,
                    words=100,
                    processos_found=1,
                    cpfs_found=2,
                ),
                BenchmarkMetrics(
                    engine_name="TestEngine",
                    document_path="test2.pdf",
                    document_category="peticoes",
                    processing_time=2.0,
                    characters_extracted=1000,
                    words=200,
                    processos_found=1,
                    cnpjs_found=1,
                ),
            ],
        )
        assert result.total_documents == 2
        assert result.avg_processing_time == 1.5
        assert result.total_characters == 1500
        assert result.total_words == 300
        assert result.total_processos == 2
        assert result.total_cpfs == 2
        assert result.total_cnpjs == 1


class TestBenchmarkRunner:
    @pytest.fixture
    def runner(self, tmp_path):
        return BenchmarkRunner(tmp_path)

    def test_discover_documents_empty(self, runner):
        docs = runner.discover_documents()
        assert len(docs) == 0

    def test_discover_documents_pdf_only(self, tmp_path):
        (tmp_path / "contratos").mkdir()
        (tmp_path / "contratos" / "test.pdf").write_bytes(b"%PDF-1.4")
        (tmp_path / "contratos" / "test.txt").write_text("text")

        runner = BenchmarkRunner(tmp_path)
        docs = runner.discover_documents()
        assert "contratos" in docs
        assert len(docs["contratos"]) == 1
        assert docs["contratos"][0].suffix == ".pdf"


class TestBenchmarkReport:
    def test_generate_report(self):
        results = [
            BenchmarkResult(
                engine_name="Engine1",
                metrics=[
                    BenchmarkMetrics(
                        engine_name="Engine1",
                        document_path="test.pdf",
                        document_category="contratos",
                        processing_time=1.0,
                        characters_extracted=500,
                        words=100,
                        processos_found=1,
                        cpfs_found=2,
                    ),
                ],
            ),
        ]

        report = BenchmarkReport(results)
        content = report.generate()

        assert "Benchmark de Conversão" in content
        assert "Engine1" in content
        assert "500" in content
        assert "Métricas Jurídicas" in content

    def test_save_report(self, tmp_path):
        results = [
            BenchmarkResult(engine_name="Engine1"),
        ]

        report = BenchmarkReport(results)
        output_path = tmp_path / "BENCHMARK.md"
        report.save(output_path)

        assert output_path.exists()
        content = output_path.read_text(encoding="utf-8")
        assert "Benchmark de Conversão" in content
