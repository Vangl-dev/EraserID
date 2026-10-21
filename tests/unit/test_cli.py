from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from cli import _build_parser, run


class TestCLIParser:
    def test_default_mode(self):
        parser = _build_parser()
        args = parser.parse_args(["doc.pdf"])
        assert args.files == ["doc.pdf"]
        assert args.markdown is False
        assert args.anonymize is False
        assert args.output is None
        assert args.verbose is False

    def test_markdown_flag(self):
        parser = _build_parser()
        args = parser.parse_args(["--markdown", "doc.pdf"])
        assert args.markdown is True
        assert args.anonymize is False

    def test_anonymize_flag(self):
        parser = _build_parser()
        args = parser.parse_args(["--anonymize", "doc.pdf"])
        assert args.anonymize is True

    def test_markdown_and_anonymize_mutually_exclusive(self):
        parser = _build_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["--markdown", "--anonymize", "doc.pdf"])

    def test_multiple_files(self):
        parser = _build_parser()
        args = parser.parse_args(["a.pdf", "b.pdf", "c.pdf"])
        assert len(args.files) == 3

    def test_output_flag(self):
        parser = _build_parser()
        args = parser.parse_args(["-o", "/tmp/out", "doc.pdf"])
        assert args.output == "/tmp/out"

    def test_verbose_flag(self):
        parser = _build_parser()
        args = parser.parse_args(["-v", "doc.pdf"])
        assert args.verbose is True


class TestCLIRun:
    def test_nonexistent_file_returns_1(self):
        result = run(["nonexistent.pdf"])
        assert result == 1

    def test_markdown_mode_calls_engine(self, tmp_path):
        source = tmp_path / "test.pdf"
        source.touch()

        mock_result = MagicMock()
        mock_result.content = "# Hello\n\nWorld"
        mock_result.mapping = None

        with patch("src.engines.mineru_engine.MinerUEngine") as MockEngine, \
             patch("src.document_pipeline.normalize.normalize_markdown", return_value="# Hello\n\nWorld") as mock_norm:
            instance = MockEngine.return_value
            instance.can_convert.return_value = True
            instance.convert.return_value = mock_result

            result = run(["--markdown", str(source)])

            assert result == 0
            instance.convert.assert_called_once_with(source)
            mock_norm.assert_called_once_with(mock_result.content)

            md_path = tmp_path / "test.md"
            assert md_path.exists()
            assert md_path.read_text(encoding="utf-8") == "# Hello\n\nWorld"

    def test_anonymize_mode_calls_service(self, tmp_path):
        source = tmp_path / "test.pdf"
        source.touch()

        mock_service = MagicMock()

        with patch("src.bootstrap.create_services", return_value=mock_service):
            result = run(["--anonymize", str(source)])

            assert result == 0
            mock_service.process_file.assert_called_once()
            call_args = mock_service.process_file.call_args
            assert call_args[0][0] == source
            assert call_args[0][1] == "anonymization"
            assert call_args[0][2]["conversion_engine"] == "mineru"
            assert call_args[0][2]["exports"]["anonymized"] is True

    def test_default_mode_calls_anonymize(self, tmp_path):
        source = tmp_path / "test.pdf"
        source.touch()

        mock_service = MagicMock()

        with patch("src.bootstrap.create_services", return_value=mock_service):
            result = run([str(source)])

            assert result == 0
            mock_service.process_file.assert_called_once()

    def test_unsupported_format_returns_1(self, tmp_path):
        source = tmp_path / "test.xyz"
        source.touch()

        with patch("src.engines.mineru_engine.MinerUEngine") as MockEngine:
            MockEngine.return_value.can_convert.return_value = False
            result = run(["--markdown", str(source)])
            assert result == 1

    def test_propagation_of_processing_error(self, tmp_path):
        source = tmp_path / "test.pdf"
        source.touch()

        mock_service = MagicMock()
        mock_service.process_file.side_effect = RuntimeError("MinerU falhou")

        with patch("src.bootstrap.create_services", return_value=mock_service):
            result = run(["--anonymize", str(source)])
            assert result == 1

    def test_output_directory_flag(self, tmp_path):
        source = tmp_path / "test.pdf"
        source.touch()
        out_dir = tmp_path / "saida"
        out_dir.mkdir()

        mock_service = MagicMock()

        with patch("src.bootstrap.create_services", return_value=mock_service):
            result = run(["-o", str(out_dir), "--anonymize", str(source)])

            assert result == 0
            call_args = mock_service.process_file.call_args
            assert call_args[0][2]["output_path"] == out_dir

    def test_multiple_files(self, tmp_path):
        source1 = tmp_path / "a.pdf"
        source2 = tmp_path / "b.pdf"
        source1.touch()
        source2.touch()

        mock_service = MagicMock()

        with patch("src.bootstrap.create_services", return_value=mock_service):
            result = run(["--anonymize", str(source1), str(source2)])

            assert result == 0
            assert mock_service.process_file.call_count == 2

    def test_partial_failure_returns_1(self, tmp_path):
        source1 = tmp_path / "a.pdf"
        source2 = tmp_path / "b.pdf"
        source1.touch()
        source2.touch()

        mock_service = MagicMock()
        mock_service.process_file.side_effect = RuntimeError("falha")

        with patch("src.bootstrap.create_services", return_value=mock_service):
            result = run(["--anonymize", str(source1), str(source2)])
            assert result == 1
