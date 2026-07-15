from pathlib import Path

from scripts.compare_engines import (
    analyze_content,
    compute_diff,
    EngineMetrics,
    ComparisonResult,
    generate_markdown_report,
)


class TestAnalyzeContent:
    """Testes para a função analyze_content."""

    def test_empty_content(self):
        result = analyze_content("")
        assert result["characters"] == 0
        assert result["words"] == 0
        assert result["lines"] == 0

    def test_simple_text(self):
        content = "Hello World"
        result = analyze_content(content)
        assert result["characters"] == 11
        assert result["words"] == 2
        assert result["lines"] == 1

    def test_multiline_text(self):
        content = "Line 1\nLine 2\nLine 3"
        result = analyze_content(content)
        assert result["lines"] == 3

    def test_tables_detection(self):
        content = "| col1 | col2 |\n|------|------|\n| a | b |"
        result = analyze_content(content)
        assert result["tables"] >= 1

    def test_titles_detection(self):
        content = "# Title 1\n## Title 2\n### Title 3"
        result = analyze_content(content)
        assert result["titles"] == 3

    def test_processos_detection(self):
        content = "Processo 0001234-56.2024.8.26.0001"
        result = analyze_content(content)
        assert result["processos"] == 1

    def test_cpfs_detection(self):
        content = "CPF: 123.456.789-00"
        result = analyze_content(content)
        assert result["cpfs"] == 1

    def test_cnpjs_detection(self):
        content = "CNPJ: 12.345.678/0001-90"
        result = analyze_content(content)
        assert result["cnpjs"] == 1

    def test_datas_detection(self):
        content = "Data: 01/01/2024"
        result = analyze_content(content)
        assert result["datas"] == 1

    def test_valores_detection(self):
        content = "Valor: R$ 1.234,56"
        result = analyze_content(content)
        assert result["valores"] == 1

    def test_artigos_detection(self):
        content = "Art. 123 do Código"
        result = analyze_content(content)
        assert result["artigos"] == 1


class TestComputeDiff:
    """Testes para a função compute_diff."""

    def test_identical_content(self):
        content = "Same content"
        result = compute_diff(content, content)
        assert result["is_identical"] is True
        assert result["diff_percentage"] == 0.0

    def test_different_content(self):
        content_a = "Line 1\nLine 2"
        content_b = "Line 1\nLine 3"
        result = compute_diff(content_a, content_b)
        assert result["is_identical"] is False
        assert result["diff_percentage"] > 0

    def test_empty_content(self):
        result = compute_diff("", "")
        assert result["is_identical"] is True

    def test_one_empty(self):
        result = compute_diff("Content", "")
        assert result["is_identical"] is False
        assert result["lines_added"] > 0


class TestEngineMetrics:
    """Testes para a dataclass EngineMetrics."""

    def test_create_metrics(self):
        metrics = EngineMetrics(engine_name="Test", success=True)
        assert metrics.engine_name == "Test"
        assert metrics.success is True
        assert metrics.characters == 0

    def test_failed_metrics(self):
        metrics = EngineMetrics(
            engine_name="Test", success=False, error_message="Error"
        )
        assert metrics.success is False
        assert metrics.error_message == "Error"


class TestComparisonResult:
    """Testes para a dataclass ComparisonResult."""

    def test_create_result(self):
        result = ComparisonResult(
            document_path="/path/to/doc.pdf", document_name="doc.pdf"
        )
        assert result.document_name == "doc.pdf"
        assert len(result.engines) == 0


class TestGenerateMarkdownReport:
    """Testes para a função generate_markdown_report."""

    def test_generate_report_with_successful_engines(self):
        result = ComparisonResult(
            document_path="/path/to/doc.pdf",
            document_name="doc.pdf",
            engines=[
                EngineMetrics(
                    engine_name="PyMuPDF",
                    success=True,
                    processing_time=0.1,
                    characters=1000,
                    words=200,
                    processos_found=1,
                    cpfs_found=2,
                ),
                EngineMetrics(
                    engine_name="Docling",
                    success=True,
                    processing_time=1.0,
                    characters=1100,
                    words=210,
                    processos_found=1,
                    cpfs_found=2,
                ),
            ],
        )

        report = generate_markdown_report(result)
        assert "PyMuPDF" in report
        assert "Docling" in report
        assert "Comparação de Engines" in report

    def test_generate_report_with_failed_engine(self):
        result = ComparisonResult(
            document_path="/path/to/doc.pdf",
            document_name="doc.pdf",
            engines=[
                EngineMetrics(
                    engine_name="PyMuPDF",
                    success=True,
                    processing_time=0.1,
                    characters=1000,
                ),
                EngineMetrics(
                    engine_name="OCR",
                    success=False,
                    error_message="Not implemented",
                ),
            ],
        )

        report = generate_markdown_report(result)
        assert "PyMuPDF" in report
        assert "OCR" in report
        assert "Erros" in report
        assert "Not implemented" in report


class TestMainScript:
    """Testes para o script principal."""

    def test_script_exists(self):
        script_path = (
            Path(__file__).parent.parent.parent / "scripts" / "compare_engines.py"
        )
        assert script_path.exists()

    def test_script_is_executable(self):
        script_path = (
            Path(__file__).parent.parent.parent / "scripts" / "compare_engines.py"
        )
        content = script_path.read_text()
        assert "def main():" in content
        assert "argparse" in content
