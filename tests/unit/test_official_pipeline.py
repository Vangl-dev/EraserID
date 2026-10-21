from pathlib import Path
from unittest.mock import MagicMock

from src.core.models.document import DocumentResult
from src.services.pipeline_engine import PipelineEngine


def test_official_pipeline_exports_original_anonymized_and_validation(tmp_path, monkeypatch):
    engine = PipelineEngine(MagicMock(), MagicMock(), MagicMock(), MagicMock())
    source = tmp_path / "processo.pdf"
    source.touch()
    converted = DocumentResult(
        original_path=source,
        content="<!-- PAGE:1 -->\n\n# Documento\n\nCPF: 123.456.789-00",
    )
    monkeypatch.setattr(engine, "_run_conversion", lambda *_: converted)

    result = engine._run_official_pipeline(
        source,
        {"conversion_engine": "mineru", "exports": {"markdown": True, "anonymized": True},
         "diagnostics": True, "output_path": tmp_path},
    )

    markdown = (tmp_path / "processo.md").read_text(encoding="utf-8")
    anonymized = (tmp_path / "processo_anon.md").read_text(encoding="utf-8")
    assert "123.456.789-00" in markdown
    assert "[CPF_001]" in anonymized
    assert "<!-- PAGE:1 -->" in anonymized
    assert (tmp_path / "processo_validation.json").exists()
    assert result.metadata["validation"]["valid"] is True
