from pathlib import Path
from unittest.mock import MagicMock, patch

import fitz
import pytest
import requests

from src.engines.mineru_engine import APIMode, MinerUAPIError, MinerUClient, MinerUEngine


SAMPLE_PDF = Path("tests/fixtures/pdf/peticoes/peticao_simples.pdf")


def _api_response(data: dict) -> MagicMock:
    response = MagicMock()
    response.status_code = 200
    response.json.return_value = {"code": 0, "data": data}
    return response


def test_agent_upload_requests_portuguese_ocr_and_signed_url():
    client = MinerUClient(api_key="", api_url="https://mineru.net/api/v4")
    client._session = MagicMock()
    client._session.request.return_value = _api_response({"task_id": "task-1", "file_url": "https://upload.test/file"})

    task_id, upload_url = client._request_upload_url(SAMPLE_PDF, "1-20")

    assert client.mode == APIMode.AGENT
    assert (task_id, upload_url) == ("task-1", "https://upload.test/file")
    payload = client._session.request.call_args.kwargs["json"]
    assert payload["language"] == "pt"
    assert payload["is_ocr"] is True
    assert payload["page_range"] == "1-20"


def test_standard_upload_uses_bearer_header_and_page_ranges():
    client = MinerUClient(api_key="secret-for-test", api_url="https://mineru.net/api/v4")
    client._session = MagicMock()
    client._session.headers = {"Authorization": "Bearer secret-for-test"}
    client._session.request.return_value = _api_response({"batch_id": "batch-1", "file_urls": ["https://upload.test/file"]})

    task_id, _ = client._request_upload_url(SAMPLE_PDF, "21-40")

    assert client.mode == APIMode.STANDARD
    assert task_id == "batch-1"
    assert client._session.headers["Authorization"] == "Bearer secret-for-test"
    assert client._session.request.call_args.kwargs["json"]["files"][0]["page_ranges"] == "21-40"


def _multi_page_pdf(path: Path, pages: int) -> Path:
    with fitz.open() as doc:
        for number in range(1, pages + 1):
            doc.new_page().insert_text((72, 72), f"Página {number}")
        doc.save(path)
    return path


def test_large_pdf_has_one_marker_per_page_and_reports_outer_ranges(monkeypatch, tmp_path):
    events = []
    uploaded = []
    client = MinerUClient(api_key="test", progress_callback=lambda stage, data: events.append((stage, data)))
    monkeypatch.setattr(client, "_page_count", lambda _: 41)

    def fake_convert_range(page_file, page_range=None):
        with fitz.open(page_file) as doc:
            uploaded.append((doc.page_count, doc[0].get_text().strip(), page_range))
        return "conteúdo"

    monkeypatch.setattr(client, "_convert_range", fake_convert_range)

    result = client._convert_paginated_pdf(_multi_page_pdf(tmp_path / "grande.pdf", 41))

    assert [f"<!-- PAGE:{page} -->" for page in range(1, 42)] == [
        line for line in result.splitlines() if line.startswith("<!-- PAGE:")
    ]
    assert [data["page_range"] for stage, data in events if stage == "chunk"] == ["1-20", "21-40", "41-41"]
    # Cada envio é um PDF de uma página só: o documento inteiro nunca é reenviado. As páginas
    # vão em paralelo, então a ordem de envio varia; a do Markdown não (conferida acima).
    assert sorted(uploaded, key=lambda item: int(item[1].split()[1])) == [
        (1, f"Página {page}", None) for page in range(1, 42)
    ]


def test_paginas_vao_ao_mineru_ate_dez_por_vez_e_o_markdown_fica_em_ordem(monkeypatch, tmp_path):
    import threading
    import time

    client = MinerUClient(api_key="test")
    monkeypatch.setattr(client, "_page_count", lambda _: 20)
    lock, running, peak = threading.Lock(), [0], [0]

    def fake_convert_range(page_file, page_range=None):
        with lock:
            running[0] += 1
            peak[0] = max(peak[0], running[0])
        with fitz.open(page_file) as doc:
            text = doc[0].get_text().strip()
        time.sleep(0.05)
        with lock:
            running[0] -= 1
        return text

    monkeypatch.setattr(client, "_convert_range", fake_convert_range)

    result = client._convert_paginated_pdf(_multi_page_pdf(tmp_path / "vinte.pdf", 20))

    assert peak[0] == MinerUClient.PARALLEL_PAGES == 10
    assert [line for line in result.splitlines() if line.startswith("Página")] == [
        f"Página {page}" for page in range(1, 21)
    ]


def test_falha_numa_pagina_interrompe_o_envio_e_apaga_as_copias(monkeypatch, tmp_path):
    client = MinerUClient(api_key="test")
    monkeypatch.setattr(client, "_page_count", lambda _: 20)
    workdirs = set()

    def fake_convert_range(page_file, page_range=None):
        workdirs.add(page_file.parent)
        raise MinerUAPIError("falha simulada")

    monkeypatch.setattr(client, "_convert_range", fake_convert_range)

    with pytest.raises(MinerUAPIError, match="falha simulada"):
        client._convert_paginated_pdf(_multi_page_pdf(tmp_path / "vinte.pdf", 20))
    assert workdirs and not any(path.exists() for path in workdirs)


def test_upload_name_never_reveals_original_file_name():
    client = MinerUClient(api_key="", api_url="https://mineru.net/api/v4")
    client._session = MagicMock()
    client._session.request.return_value = _api_response({"task_id": "t", "file_url": "https://upload.test/f"})

    client._request_upload_url(Path("Processo Mariana Souza 123.pdf"))

    sent_name = client._session.request.call_args.kwargs["json"]["file_name"]
    assert "Mariana" not in sent_name
    assert sent_name.endswith(".pdf")


def test_engine_accepts_only_pdf_because_only_pdf_can_be_redacted():
    engine = MinerUEngine()

    assert engine.can_convert(Path("documento.pdf"))
    assert not engine.can_convert(Path("documento.docx"))
    assert not engine.can_convert(Path("imagem.png"))
    assert not engine.can_convert(Path("documento.odt"))


# ---------------------------------------------------------------------------
# Regressão: upload PUT para URL assinada do OSS não pode herdar os headers
# da Session (Content-Type: application/json invalida a assinatura -> HTTP 403)
# ---------------------------------------------------------------------------

SIGNED_URL = "https://mineru.oss-cn-shanghai.aliyuncs.com/api-upload/extract/arquivo.png?Expires=0&Signature=xxx"


def _client_with_session() -> MinerUClient:
    """Cliente em modo AGENT com Session contendo Content-Type: application/json."""
    client = MinerUClient(api_key="", api_url="https://mineru.net/api/v4")
    client._session.headers.update({"Content-Type": "application/json"})
    return client


def test_upload_put_nao_herda_content_type_da_session(tmp_path: Path):
    """O PUT para a URL assinada NÃO usa a Session (sem Content-Type: application/json)."""
    document = tmp_path / "documento.png"
    document.write_bytes(b"conteudo-do-arquivo")

    client = _client_with_session()
    client._session = MagicMock()  # se _upload usasse a Session, o teste falharia
    response = MagicMock()
    response.status_code = 200

    with patch("src.engines.mineru_engine.requests.put", return_value=response) as put_mock:
        client._upload(document, SIGNED_URL)

    put_mock.assert_called_once()
    assert put_mock.call_args.args[0] == SIGNED_URL
    # A Session nunca deve ser usada no PUT:
    client._session.put.assert_not_called()


def test_upload_put_nao_envia_content_type_application_json(tmp_path: Path):
    """Header efetivamente enviado no PUT não pode conter Content-Type da Session."""
    document = tmp_path / "documento.png"
    document.write_bytes(b"conteudo-do-arquivo")

    client = _client_with_session()
    captured: dict = {}

    def fake_request(self, method, url, **kwargs):
        captured["method"] = method
        captured["url"] = url
        captured["headers"] = {**dict(self.headers), **dict(kwargs.get("headers") or {})}
        body = kwargs.get("data")
        captured["body"] = body.read() if hasattr(body, "read") else body
        resp = MagicMock()
        resp.status_code = 200
        return resp

    with patch.object(requests.Session, "request", fake_request):
        client._upload(document, SIGNED_URL)

    assert captured["method"].upper() == "PUT"
    assert captured["url"] == SIGNED_URL
    assert captured["headers"].get("Content-Type") != "application/json"
    assert captured["body"] == b"conteudo-do-arquivo"


def test_upload_put_envia_o_arquivo_normalmente(tmp_path: Path):
    """O upload continua enviando o conteúdo do arquivo via data=<stream>."""
    document = tmp_path / "documento.png"
    document.write_bytes(b"conteudo-do-arquivo")

    client = _client_with_session()
    captured: dict = {}

    def fake_put(url, data=None, timeout=None):
        captured["url"] = url
        captured["body"] = data.read()  # lido enquanto o arquivo está aberto
        captured["timeout"] = timeout
        resp = MagicMock()
        resp.status_code = 200
        return resp

    with patch("src.engines.mineru_engine.requests.put", side_effect=fake_put):
        client._upload(document, SIGNED_URL)

    assert captured["url"] == SIGNED_URL
    assert captured["body"] == b"conteudo-do-arquivo"
    assert captured["timeout"] == client._timeout


def test_upload_put_aceita_status_201(tmp_path: Path):
    document = tmp_path / "documento.png"
    document.write_bytes(b"dados")

    client = _client_with_session()
    response = MagicMock()
    response.status_code = 201

    with patch("src.engines.mineru_engine.requests.put", return_value=response):
        client._upload(document, SIGNED_URL)


def test_upload_put_erro_http_continua_lancando_403(tmp_path: Path):
    """Falha do PUT ainda gera 'Falha no upload: HTTP 403'."""
    document = tmp_path / "documento.png"
    document.write_bytes(b"dados")

    client = _client_with_session()
    response = MagicMock()
    response.status_code = 403

    with patch("src.engines.mineru_engine.requests.put", return_value=response):
        with pytest.raises(MinerUAPIError, match="Falha no upload: HTTP 403"):
            client._upload(document, SIGNED_URL)


def test_upload_rejeita_url_nao_https(tmp_path: Path):
    """Hardening P5 continua ativo no upload."""
    document = tmp_path / "documento.png"
    document.write_bytes(b"dados")

    client = _client_with_session()

    with pytest.raises(MinerUAPIError, match="não utiliza HTTPS"):
        client._upload(document, "http://mineru.oss-cn-shanghai.aliyuncs.com/arquivo.png")


def test_requisicoes_da_api_continuam_usando_a_session():
    """O POST de solicitação de upload segue usando a Session (JSON da API)."""
    client = _client_with_session()
    client._session = MagicMock()
    response = MagicMock()
    response.status_code = 200
    response.json.return_value = {
        "code": 0,
        "data": {"task_id": "t-1", "file_url": "https://upload.test/f"},
    }
    client._session.request.return_value = response

    client._request_upload_url(Path("documento.png"))

    client._session.request.assert_called_once()
    assert client._session.request.call_args.args[0] == "POST"
