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

    def test_markdown_mode_calls_pipeline_without_anonymized_output(self, tmp_path):
        source = tmp_path / "test.pdf"
        source.touch()
        mock_service = MagicMock()

        with patch("src.bootstrap.create_services", return_value=mock_service):
            result = run(["--markdown", str(source)])

        assert result == 0
        file_path, _, config = mock_service.process_file.call_args.args
        assert file_path == source
        assert config["exports"] == {"markdown": True, "anonymized": False}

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
        mock_service = MagicMock()
        mock_service.process_file.side_effect = ValueError("Formato não suportado")

        with patch("src.bootstrap.create_services", return_value=mock_service):
            assert run(["--markdown", str(source)]) == 1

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


class TestCLIReview:
    """Etapa 5: a CLI só envia o PDF tarjado com --confirmar."""

    @staticmethod
    def _request(tmp_path):
        from src.document_pipeline.review import NameCandidate, ReviewRequest

        return ReviewRequest(
            source=tmp_path / "peticao.pdf", redacted_pdf=tmp_path / "tarjado.pdf",
            summary={"by_type": {"CPF": 2, "PESSOA": 3}},
            candidates=[NameCandidate("Zenwal Montalvo Tordesi", (2,))], image_pages=[4],
        )

    def test_sem_confirmar_mostra_a_revisao_e_cancela(self, tmp_path, capsys):
        from cli import _review_callback

        decision = _review_callback(False, [])(self._request(tmp_path))

        out = capsys.readouterr().out
        assert decision.approved is False
        assert "2 CPF, 3 PESSOA" in out
        assert "Zenwal Montalvo Tordesi  (pág. 2)" in out
        assert "Páginas com imagem (assinatura, carimbo, foto): 4" in out

    def test_com_confirmar_aprova_e_leva_os_nomes_a_tarjar(self, tmp_path):
        from cli import _review_callback

        decision = _review_callback(True, ["Zenwal Montalvo Tordesi"])(self._request(tmp_path))

        assert decision.approved is True
        assert decision.extra_names == ["Zenwal Montalvo Tordesi"]

    def test_revisao_cancelada_retorna_3_e_diz_que_nada_foi_enviado(self, tmp_path, capsys):
        from src.document_pipeline.review import ReviewCancelled

        source = tmp_path / "peticao.pdf"
        source.touch()
        mock_service = MagicMock()
        mock_service.process_file.side_effect = ReviewCancelled("cancelado")

        with patch("src.bootstrap.create_services", return_value=mock_service):
            assert run([str(source)]) == 3

        assert "Nada foi enviado ao MinerU (peticao.pdf)" in capsys.readouterr().out

    def test_config_leva_a_revisao_ao_pipeline(self, tmp_path):
        source = tmp_path / "peticao.pdf"
        source.touch()
        mock_service = MagicMock()

        with patch("src.bootstrap.create_services", return_value=mock_service):
            run(["--confirmar", "--tarjar", "Fulano de Tal", str(source)])

        config = mock_service.process_file.call_args.args[2]
        assert callable(config["review_callback"])


class TestCLIRestore:
    """Etapa 6: restaurar os dados reais na resposta da IA."""

    def test_restaura_a_resposta_ao_lado_do_arquivo(self, tmp_path, capsys):
        import yaml

        mapa = tmp_path / "peticao_mapa.yml"
        mapa.write_text(yaml.dump({"MARIANA SOUZA FERREIRA": "[REQUERENTE_001]"}, allow_unicode=True),
                        encoding="utf-8")
        resposta = tmp_path / "resposta.md"
        resposta.write_text("A [REQUERENTE_001] tem razão.", encoding="utf-8")

        assert run(["--restaurar", str(resposta), "--mapa", str(mapa)]) == 0

        saida = tmp_path / "resposta_restaurada.md"
        assert saida.read_text(encoding="utf-8") == "A Mariana Souza Ferreira tem razão."
        assert str(saida) in capsys.readouterr().out

    def test_restaurar_sem_mapa_e_erro(self, tmp_path, capsys):
        resposta = tmp_path / "resposta.md"
        resposta.write_text("x", encoding="utf-8")

        assert run(["--restaurar", str(resposta)]) == 1
        assert "--mapa" in capsys.readouterr().err

    def test_sem_arquivos_e_sem_restaurar_e_erro_de_uso(self):
        with pytest.raises(SystemExit):
            run([])


def test_revisao_no_terminal_avisa_paginas_lidas_por_ocr(tmp_path, capsys):
    from cli import _review_callback
    from src.document_pipeline.review import ReviewRequest

    request = ReviewRequest(source=tmp_path / "p.pdf", redacted_pdf=tmp_path / "t.pdf",
                            summary={"by_type": {}}, candidates=[], image_pages=[], ocr_pages=[2])
    _review_callback(False, [])(request)

    assert "Páginas digitalizadas, lidas por OCR: 2" in capsys.readouterr().out


def test_opcao_mineru_docx_vai_para_o_pipeline(tmp_path):
    source = tmp_path / "peticao.docx"
    source.touch()
    mock_service = MagicMock()

    with patch("src.bootstrap.create_services", return_value=mock_service):
        run(["--mineru-docx", str(source)])

    assert mock_service.process_file.call_args.args[2]["mineru_documents"] is True


def test_diagnostico_imprime_relatorio_sem_dados(tmp_path, capsys):
    import fitz

    source = tmp_path / "peticao.pdf"
    with fitz.open() as doc:
        doc.new_page().insert_textbox(fitz.Rect(72, 72, 500, 400),
                                      "Requerente: MARIANA SOUZA FERREIRA, CPF 123.456.789-09.", fontsize=10)
        doc.save(source)

    assert run(["--diagnostico", str(source)]) == 0

    out = capsys.readouterr().out
    assert '"leaks": []' in out and "123.456" not in out and "MARIANA" not in out
