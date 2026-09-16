from pathlib import Path
from unittest.mock import MagicMock

from src.engines.mineru_engine import APIMode, MinerUClient, MinerUEngine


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


def test_large_pdf_has_one_marker_per_page_and_reports_outer_ranges(monkeypatch):
    events = []
    client = MinerUClient(api_key="test", progress_callback=lambda stage, data: events.append((stage, data)))
    monkeypatch.setattr(client, "_page_count", lambda _: 41)
    monkeypatch.setattr(client, "_convert_range", lambda _, page_range: f"conteúdo {page_range}")

    result = client._convert_paginated_pdf(SAMPLE_PDF)

    assert [f"<!-- PAGE:{page} -->" for page in range(1, 42)] == [
        line for line in result.splitlines() if line.startswith("<!-- PAGE:")
    ]
    assert [data["page_range"] for stage, data in events if stage == "chunk"] == ["1-20", "21-40", "41-41"]


def test_engine_accepts_official_mineru_formats():
    engine = MinerUEngine()

    assert engine.can_convert(Path("documento.pdf"))
    assert engine.can_convert(Path("documento.docx"))
    assert engine.can_convert(Path("imagem.png"))
    assert not engine.can_convert(Path("documento.odt"))
