"""Só converter (DECISION-020): PDF sem dados pessoais vai sem tarja, só com confirmação."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import fitz

from cli import EXIT_AWAITING_CONFIRMATION, run
from src.core.models.document import DocumentResult
from src.engines.mineru_engine import MinerUEngine
from src.services.pipeline_engine import PipelineEngine


def _book_pdf(path: Path) -> Path:
    with fitz.open() as doc:
        doc.new_page().insert_text((72, 72), "Hino 12 - Cantai ao Senhor")
        doc.set_metadata({"author": "Fulano Ficticio", "title": "hinario"})
        doc.save(path)
    return path


def test_so_converter_envia_sem_tarja_e_sem_metadados(tmp_path):
    source = _book_pdf(tmp_path / "hinario.pdf")
    sent = {}

    def fake_convert(_client, path):
        with fitz.open(path) as doc:
            sent["text"] = doc[0].get_text()
            sent["metadata"] = {k: v for k, v in doc.metadata.items() if v}
        sent["name"] = path.name
        return "# Hino 12"

    with patch("src.engines.mineru_engine.MinerUClient.convert", fake_convert), \
            patch("src.engines.mineru_engine.redact_pdf") as redact:
        result = MinerUEngine(convert_only=True).convert(source)

    redact.assert_not_called()
    assert "Hino 12" in sent["text"]
    assert "author" not in sent["metadata"] and "title" not in sent["metadata"]
    assert "hinario" not in sent["name"]
    assert result.metadata["convert_only"] is True
    assert result.mapping == {}


def test_sem_a_opcao_o_pdf_continua_passando_pela_tarja(tmp_path):
    source = _book_pdf(tmp_path / "hinario.pdf")

    with patch("src.engines.mineru_engine.MinerUClient.convert") as convert, \
            patch("src.engines.mineru_engine.redact_pdf", side_effect=RuntimeError("tarja")):
        try:
            MinerUEngine().convert(source)
        except RuntimeError:
            pass

    convert.assert_not_called()


def test_pipeline_so_converter_grava_so_o_markdown(tmp_path, monkeypatch):
    engine = PipelineEngine(MagicMock(), MagicMock(), MagicMock(), MagicMock())
    source = tmp_path / "hinario.pdf"
    source.touch()
    converted = DocumentResult(original_path=source, content="<!-- PAGE:1 -->\n\n# Hino 12",
                               metadata={"convert_only": True})
    monkeypatch.setattr(engine, "_run_conversion", lambda *_: converted)

    engine._run_official_pipeline(source, {
        "conversion_engine": "mineru", "convert_only": True,
        "exports": {"markdown": True, "anonymized": True, "yaml": True},
        "diagnostics": True, "output_path": tmp_path,
    })

    assert "# Hino 12" in (tmp_path / "hinario.md").read_text(encoding="utf-8")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["hinario.md", "hinario.pdf"]


def test_cli_so_converter_exige_confirmar(tmp_path, capsys):
    source = _book_pdf(tmp_path / "hinario.pdf")
    service = MagicMock()

    with patch("src.bootstrap.create_services", return_value=service):
        code = run(["--so-converter", str(source)])

    assert code == EXIT_AWAITING_CONFIRMATION
    service.process_file.assert_not_called()
    assert "Nada foi enviado" in capsys.readouterr().out


def test_cli_so_converter_com_confirmar_liga_a_opcao(tmp_path):
    source = _book_pdf(tmp_path / "hinario.pdf")
    service = MagicMock()

    with patch("src.bootstrap.create_services", return_value=service):
        assert run(["--so-converter", "--confirmar", str(source)]) == 0

    assert service.process_file.call_args.args[2]["convert_only"] is True


def test_cli_so_converter_recusa_outros_formatos(tmp_path):
    source = tmp_path / "peticao.docx"
    source.touch()
    service = MagicMock()

    with patch("src.bootstrap.create_services", return_value=service):
        assert run(["--so-converter", "--confirmar", str(source)]) == 1

    service.process_file.assert_not_called()
