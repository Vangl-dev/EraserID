"""Testes unitários para os 5 hardenings de segurança (P1, P5, P6, P7, P10)."""

import io
import subprocess
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.engines.mineru_engine import (
    MAX_DECOMPRESSED_BYTES,
    MAX_DOWNLOAD_BYTES,
    MAX_ZIP_MEMBERS,
    MinerUAPIError,
    MinerUClient,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_zip(members: dict[str, bytes] | None = None, member_name: str = "full.md",
              content: bytes | None = None) -> bytes:
    """Cria um ZIP em memória para testes."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        if members:
            for name, data in members.items():
                zf.writestr(name, data)
        else:
            zf.writestr(member_name, content or b"conteudo de teste")
    return buf.getvalue()


def _make_large_zip(member_name: str = "full.md", size: int = 1024) -> bytes:
    """Cria um ZIP com conteúdo descomprimido de tamanho específico."""
    content = b"A" * size
    return _make_zip(member_name=member_name, content=content)


# ===========================================================================
# P1 — ZIP bomb / limite de processamento
# ===========================================================================

class TestP1ZipBombProtection:
    """Proteção contra ZIP bombs e downloads excessivamente grandes."""

    def test_zip_normal_funciona(self, tmp_path: Path) -> None:
        """ZIP com tamanho normal deve funcionar."""
        zip_data = _make_zip(content=b"Hello World")
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Length": str(len(zip_data))}
        mock_response.iter_content = lambda chunk_size, **kw: [zip_data]
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response):
            result = client._download("https://cdn.mineru.net/result.zip")

        assert result == "Hello World"

    def test_zip_acima_do_limite_de_download(self, tmp_path: Path) -> None:
        """ZIP cujo Content-Length excede MAX_DOWNLOAD_BYTES deve ser rejeitado."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Length": str(MAX_DOWNLOAD_BYTES + 1)}
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response):
            with pytest.raises(MinerUAPIError, match="excede o limite"):
                client._download("https://cdn.mineru.net/result.zip")

    def test_zip_membro_full_md_acima_do_limite(self, tmp_path: Path) -> None:
        """Membro full.md com tamanho descomprimido excede MAX_DECOMPRESSED_BYTES."""
        zip_data = _make_large_zip(size=MAX_DECOMPRESSED_BYTES + 1)
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Length": str(len(zip_data))}
        mock_response.iter_content = lambda chunk_size, **kw: [zip_data]
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response):
            with pytest.raises(MinerUAPIError, match="excede o limite de"):
                client._download("https://cdn.mineru.net/result.zip")

    def test_zip_comprimido_pequeno_descomprimido_grande(self, tmp_path: Path) -> None:
        """Simula ZIP bomb: conteúdo comprimido pequeno, descomprimido grande."""
        # Criar conteúdo que comprime bem mas é grande descomprimido
        repetitive = b"AB" * (MAX_DECOMPRESSED_BYTES // 2 + 1)
        zip_data = _make_zip(content=repetitive)

        # O download deve ser rejeitado pelo tamanho descomprimido
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Length": str(len(zip_data))}
        mock_response.iter_content = lambda chunk_size, **kw: [zip_data]
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response):
            with pytest.raises(MinerUAPIError, match="excede o limite de"):
                client._download("https://cdn.mineru.net/result.zip")

    def test_resposta_sem_content_length(self, tmp_path: Path) -> None:
        """Resposta sem Content-Length deve usar streaming com limite de bytes."""
        zip_data = _make_zip(content=b"conteudo")
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {}  # Sem Content-Length
        mock_response.iter_content = lambda chunk_size, **kw: [zip_data]
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response):
            result = client._download("https://cdn.mineru.net/result.zip")

        assert result == "conteudo"

    def test_membros_zip_excedem_limite(self, tmp_path: Path) -> None:
        """ZIP com muitos membros deve ser rejeitado."""
        members = {f"file_{i}.md": b"x" for i in range(MAX_ZIP_MEMBERS + 1)}
        zip_data = _make_zip(members=members)
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Length": str(len(zip_data))}
        mock_response.iter_content = lambda chunk_size, **kw: [zip_data]
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response):
            with pytest.raises(MinerUAPIError, match="membros"):
                client._download("https://cdn.mineru.net/result.zip")


# ===========================================================================
# P5 — Validação de scheme HTTPS
# ===========================================================================

class TestP5UrlSchemeValidation:
    """Validação de que URLs utilizam HTTPS."""

    def test_https_aceito(self) -> None:
        """URL HTTPS não deve gerar erro."""
        # Não deve levantar exceção
        MinerUClient._validate_url_scheme("https://cdn.mineru.net/file.zip", "download")

    def test_http_rejeitado(self) -> None:
        """URL HTTP deve ser rejeitada."""
        with pytest.raises(MinerUAPIError, match="não utiliza HTTPS"):
            MinerUClient._validate_url_scheme("http://cdn.mineru.net/file.zip", "download")

    def test_ftp_rejeitado(self) -> None:
        """URL FTP deve ser rejeitada."""
        with pytest.raises(MinerUAPIError, match="não utiliza HTTPS"):
            MinerUClient._validate_url_scheme("ftp://cdn.mineru.net/file.zip", "download")

    def test_url_invalida_rejeitada(self) -> None:
        """URL sem scheme deve ser rejeitada."""
        with pytest.raises(MinerUAPIError, match="não utiliza HTTPS"):
            MinerUClient._validate_url_scheme("cdn.mineru.net/file.zip", "download")


# ===========================================================================
# P6 — Download streaming
# ===========================================================================

class TestP6StreamingDownload:
    """Download em streaming para reduzir pico de memória."""

    def test_streaming_nao_zip(self) -> None:
        """Download de conteúdo não-ZIP deve usar streaming."""
        chunks = [b"chunk1", b"chunk2", b"chunk3"]  # requests entrega bytes
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {}
        mock_response.iter_content = MagicMock(return_value=iter(chunks))
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response) as mock_get:
            result = client._download("https://cdn.mineru.net/result.md")

        mock_get.assert_called_once_with("https://cdn.mineru.net/result.md", stream=True, timeout=60)
        assert result == "chunk1chunk2chunk3"

    def test_streaming_zip(self) -> None:
        """Download de ZIP deve usar streaming."""
        zip_data = _make_zip(content=b"conteudo")
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Length": str(len(zip_data))}
        mock_response.iter_content = MagicMock(return_value=iter([zip_data]))
        mock_response.close = MagicMock()

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        with patch("src.engines.mineru_engine.requests.get", return_value=mock_response) as mock_get:
            result = client._download("https://cdn.mineru.net/result.zip")

        mock_get.assert_called_once_with("https://cdn.mineru.net/result.zip", stream=True, timeout=60)
        assert result == "conteudo"


# ===========================================================================
# P7 — HTTP 429 retry com backoff
# ===========================================================================

class TestP7Http429Retry:
    """Retry com backoff para HTTP 429 (rate limit)."""

    def test_429_seguido_de_sucesso(self) -> None:
        """429 na primeira tentativa, sucesso na segunda."""
        response_429 = MagicMock()
        response_429.status_code = 429
        response_429.headers = {}

        response_ok = MagicMock()
        response_ok.status_code = 200
        response_ok.json.return_value = {"code": 0, "data": {"task_id": "abc"}}

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None
        client._api_url = "https://mineru.net/api/v4"
        client._mode = type("Mode", (), {"value": "agent"})()
        client._session = MagicMock()
        client._session.request = MagicMock(side_effect=[response_429, response_ok])

        with patch("time.sleep") as mock_sleep:
            result = client._request_with_retry("GET", "https://example.com")

        assert result == response_ok
        assert mock_sleep.call_count == 1

    def test_429_esgota_tentativas(self) -> None:
        """429 em todas as tentativas deve levantar exceção."""
        response_429 = MagicMock()
        response_429.status_code = 429
        response_429.headers = {}

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None
        client._session = MagicMock()
        client._session.request = MagicMock(return_value=response_429)

        with patch("time.sleep"):
            with pytest.raises(MinerUAPIError, match="após 3 tentativas"):
                client._request_with_retry("GET", "https://example.com")

    def test_respeita_retry_after(self) -> None:
        """Retry-After header deve ser respeitado."""
        response_429 = MagicMock()
        response_429.status_code = 429
        response_429.headers = {"Retry-After": "0.1"}

        response_ok = MagicMock()
        response_ok.status_code = 200

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None
        client._session = MagicMock()
        client._session.request = MagicMock(side_effect=[response_429, response_ok])

        with patch("time.sleep") as mock_sleep:
            client._request_with_retry("GET", "https://example.com")

        mock_sleep.assert_called_with(0.1)


# ===========================================================================
# P10 — pdfinfo com '--'
# ===========================================================================

class TestP10PdfinfoSeparator:
    """Hardening: separador '--' nas chamadas a pdfinfo."""

    def test_caminho_normal(self, tmp_path: Path) -> None:
        """Caminho normal deve funcionar com '--'."""
        pdf = tmp_path / "documento.pdf"
        pdf.write_bytes(b"%PDF-1.4 fake")

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        mock_result = MagicMock()
        mock_result.stdout = "Pages: 5\n"

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            pages = client._page_count(pdf)

        assert pages == 5
        args = mock_run.call_args[0][0]
        assert args == ["pdfinfo", "--", str(pdf)]

    def test_caminho_com_traco(self, tmp_path: Path) -> None:
        """Caminho iniciado por '-' deve ser tratado com '--'."""
        pdf = tmp_path / "-arquivo.pdf"
        pdf.write_bytes(b"%PDF-1.4 fake")

        client = MinerUClient.__new__(MinerUClient)
        client._timeout = 60
        client._progress = None

        mock_result = MagicMock()
        mock_result.stdout = "Pages: 3\n"

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            pages = client._page_count(pdf)

        assert pages == 3
        args = mock_run.call_args[0][0]
        assert args == ["pdfinfo", "--", str(pdf)]

    def test_main_window_tambem_usa_separator(self) -> None:
        """Verifica que main_window.py também usa '--'."""
        from pathlib import Path
        import ast

        main_window = Path("ui/main_window.py").read_text()
        # Deve conter ["pdfinfo", "--", ...]
        assert '"pdfinfo", "--"' in main_window or '"pdfinfo", "--"' in main_window
