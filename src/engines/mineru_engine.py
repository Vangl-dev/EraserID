"""Conversão oficial de documentos pela API MinerU."""

from __future__ import annotations

import logging
import os
import subprocess
import tempfile
import time
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor
from enum import Enum
from io import BytesIO
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlparse

import fitz
import requests
from dotenv import load_dotenv

from src.core.models.document import ConversionMetrics, DocumentResult
from src.document_pipeline.redact import redact_pdf
from src.document_pipeline.redact_docx import redact_docx
from src.document_pipeline.review import (
    ReviewCallback,
    ReviewCancelled,
    ReviewDecision,
    ReviewRequest,
    ReviewRequiredError,
    build_docx_review_request,
    build_review_request,
)

# Formatos de texto enviados ao MinerU só com a opção ligada (etapa 8): o DOCX é
# tarjado direto no arquivo; ODT, DOC e RTF viram DOCX pelo LibreOffice antes.
DOCUMENT_SUFFIXES = frozenset({".docx", ".odt", ".ott", ".doc", ".dot", ".dotx", ".docm", ".rtf"})

logger = logging.getLogger("eraserid.mineru")

# --- Hardening: limites de segurança para download de resultados ---
# Documentos jurídicos tipicamente produzem Markdown de 1-10 MB.
# O dobro é um limite generoso que protege contra ZIP bombs.
MAX_DOWNLOAD_BYTES = 200 * 1024 * 1024       # 200 MB — tamanho máximo do download comprimido
MAX_DECOMPRESSED_BYTES = 500 * 1024 * 1024    # 500 MB — tamanho máximo descomprimido
MAX_ZIP_MEMBERS = 1000                         # limite de membros no ZIP


class MinerUConfigError(Exception):
    pass


class MinerUAPIError(Exception):
    pass


class MinerUConversionError(Exception):
    pass


class APIMode(str, Enum):
    STANDARD = "standard"
    AGENT = "agent"


ProgressCallback = Callable[[str, dict], None]


class MinerUClient:
    """Cliente MinerU: .env, URL assinada, upload, polling e download.

    A chave é lida apenas de MINERU_API_KEY e nunca é incluída em logs.
    Sem chave, a Agent API é usada com OCR em português habilitado.

    O cliente envia o arquivo que recebe. Use ``MinerUEngine``, que tarja os
    dados pessoais localmente antes do envio.
    """

    VALID_FORMATS = frozenset({
        ".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx",
        ".png", ".jpg", ".jpeg", ".jp2", ".webp", ".gif", ".bmp",
        ".tiff", ".tif",
    })
    PAGE_LIMIT = 20
    PARALLEL_PAGES = 10  # páginas enviadas ao mesmo tempo
    MAX_RETRIES = 3
    RETRY_BASE_DELAY = 1.0  # segundos

    def __init__(self, api_key: Optional[str] = None, api_url: Optional[str] = None,
                 timeout: int = 60, mode: Optional[APIMode] = None,
                 progress_callback: Optional[ProgressCallback] = None) -> None:
        load_dotenv(override=False)
        self._api_key = api_key if api_key is not None else os.environ.get("MINERU_API_KEY", "")
        self._api_url = (api_url or os.environ.get("MINERU_API_URL", "https://mineru.net/api/v4")).rstrip("/")
        self._timeout = timeout
        self._mode = mode or (APIMode.STANDARD if self._api_key else APIMode.AGENT)
        self._progress = progress_callback
        self._session = requests.Session()
        if self._mode == APIMode.STANDARD:
            self._session.headers.update({"Authorization": f"Bearer {self._api_key}"})
        self._session.headers.update({"Content-Type": "application/json"})
        logger.info("Cliente MinerU inicializado (modo: %s)", self._mode.value)

    @property
    def mode(self) -> APIMode:
        return self._mode

    def _emit(self, stage: str, **data) -> None:
        if self._progress:
            self._progress(stage, data)

    def _validate_file(self, file_path: Path) -> None:
        if not file_path.is_file():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        if file_path.suffix.lower() not in self.VALID_FORMATS:
            raise ValueError(f"Formato não suportado: {file_path.suffix}")

    def _agent_base_url(self) -> str:
        parsed = urlparse(self._api_url)
        return f"{parsed.scheme}://{parsed.netloc}"

    # --- Hardening P5: validação de scheme HTTPS ---
    @staticmethod
    def _validate_url_scheme(url: str, label: str) -> None:
        """Rejeita URLs que não utilizam HTTPS."""
        parsed = urlparse(url)
        if parsed.scheme.lower() != "https":
            raise MinerUAPIError(
                f"URL de {label} não utiliza HTTPS: {parsed.scheme}://... "
                "Apenas HTTPS é aceito por segurança."
            )

    # --- Hardening P7: retry com backoff para HTTP 429 ---
    def _request_with_retry(
        self, method: str, url: str, **kwargs
    ) -> requests.Response:
        """Executa HTTP com retry automático para 429 (rate limit).

        Respeita Retry-After quando fornecido pela API.
        """
        last_exc: requests.RequestException | None = None
        for attempt in range(self.MAX_RETRIES):
            try:
                response = self._session.request(method, url, **kwargs)
                if response.status_code != 429:
                    return response
                # 429: extrair delay do Retry-After ou usar backoff exponencial
                retry_after = response.headers.get("Retry-After")
                if retry_after:
                    try:
                        delay = float(retry_after)
                    except ValueError:
                        delay = self.RETRY_BASE_DELAY * (2 ** attempt)
                else:
                    delay = self.RETRY_BASE_DELAY * (2 ** attempt)
                logger.warning(
                    "Rate limit (429). Tentativa %d/%d. Retry em %.1fs",
                    attempt + 1, self.MAX_RETRIES, delay,
                )
                time.sleep(delay)
            except requests.RequestException as exc:
                last_exc = exc
                delay = self.RETRY_BASE_DELAY * (2 ** attempt)
                time.sleep(delay)
        if last_exc:
            raise MinerUAPIError("Falha de conexão após múltiplas tentativas") from last_exc
        raise MinerUAPIError(
            f"Limite de requisições da API MinerU excedido "
            f"(após {self.MAX_RETRIES} tentativas)"
        )

    def _response_data(self, response: requests.Response, context: str) -> dict:
        try:
            data = response.json()
        except ValueError as exc:
            raise MinerUAPIError(f"Resposta inválida durante {context}: HTTP {response.status_code}") from exc
        if response.status_code == 401:
            raise MinerUAPIError("Chave de API inválida ou expirada. Verifique MINERU_API_KEY no .env")
        if response.status_code == 413:
            raise MinerUAPIError("Arquivo muito grande para a API MinerU")
        if response.status_code >= 400:
            raise MinerUAPIError(f"Erro da API durante {context}: HTTP {response.status_code}")
        if data.get("code", 0) != 0:
            raise MinerUAPIError(f"Erro da API durante {context}: {data.get('msg', 'erro desconhecido')}")
        return data

    def _request_upload_url(self, file_path: Path, page_range: str | None = None) -> tuple[str, str]:
        # O nome do arquivo costuma conter nome de cliente ou número de processo.
        upload_name = f"{uuid.uuid4().hex}{file_path.suffix.lower()}"
        if self._mode == APIMode.STANDARD:
            file_data: dict[str, str] = {"name": upload_name}
            if page_range:
                file_data["page_ranges"] = page_range
            endpoint = f"{self._api_url}/api/v4/file-urls/batch"
            payload = {"files": [file_data], "model_version": "vlm"}
        else:
            endpoint = f"{self._agent_base_url()}/api/v1/agent/parse/file"
            payload = {"file_name": upload_name, "language": "pt", "is_ocr": True,
                       "enable_table": True, "enable_formula": True}
            if page_range:
                payload["page_range"] = page_range
        try:
            response = self._request_with_retry("POST", endpoint, json=payload, timeout=self._timeout)
        except requests.RequestException as exc:
            raise MinerUAPIError("Falha ao solicitar URL de upload") from exc
        data = self._response_data(response, "solicitação de upload").get("data", {})
        task_id = data.get("batch_id") if self._mode == APIMode.STANDARD else data.get("task_id")
        upload_url = ((data.get("file_urls") or [None])[0] if self._mode == APIMode.STANDARD else data.get("file_url"))
        if not task_id or not upload_url:
            raise MinerUAPIError("Resposta da API não contém task_id ou URL de upload")
        self._validate_url_scheme(upload_url, "upload")
        return task_id, upload_url

    def _upload(self, file_path: Path, upload_url: str) -> None:
        self._emit("uploading", file=file_path.name)
        self._validate_url_scheme(upload_url, "upload")
        try:
            with file_path.open("rb") as source:
                # Requisição independente: a Session carrega
                # Content-Type: application/json, que invalida a assinatura OSS.
                response = requests.put(upload_url, data=source, timeout=self._timeout)
        except requests.RequestException as exc:
            raise MinerUAPIError("Falha ao enviar arquivo ao MinerU") from exc
        if response.status_code not in (200, 201):
            raise MinerUAPIError(f"Falha no upload: HTTP {response.status_code}")

    def _status(self, task_id: str) -> dict:
        endpoint = (f"{self._api_url}/api/v4/extract-results/batch/{task_id}"
                    if self._mode == APIMode.STANDARD
                    else f"{self._agent_base_url()}/api/v1/agent/parse/{task_id}")
        try:
            response = self._request_with_retry("GET", endpoint, timeout=self._timeout)
        except requests.RequestException as exc:
            raise MinerUAPIError("Falha ao consultar processamento MinerU") from exc
        return self._response_data(response, "consulta de status").get("data", {})

    def _wait(self, task_id: str, poll_interval: float = 2.0, max_wait: float = 300.0) -> str:
        started = time.monotonic()
        self._emit("processing", task_id=task_id)
        while time.monotonic() - started < max_wait:
            data = self._status(task_id)
            if self._mode == APIMode.STANDARD:
                result = (data.get("extract_result") or [{}])[0]
                state, result_url, error = result.get("state"), result.get("full_zip_url"), result.get("err_msg")
            else:
                state, result_url, error = data.get("state"), data.get("markdown_url"), data.get("err_msg")
            if state == "done":
                if not result_url:
                    raise MinerUAPIError("Processamento concluído sem URL de resultado")
                return result_url
            if state == "failed":
                raise MinerUConversionError(f"MinerU não conseguiu processar o documento: {error or 'erro desconhecido'}")
            time.sleep(poll_interval)
        raise MinerUConversionError(f"Tempo máximo de espera ({max_wait}s) excedido")

    def _download(self, result_url: str) -> str:
        """Baixa o resultado do MinerU com proteção contra ZIP bombs.

        Streaming + verificação de tamanho em múltiplas camadas:
        1. Content-Length (se disponível)
        2. Bytes lidos em streaming
        3. Tamanho descomprimido do ZIP
        """
        self._emit("downloading")
        self._validate_url_scheme(result_url, "resultado")
        try:
            response = requests.get(result_url, stream=True, timeout=self._timeout)
        except requests.RequestException as exc:
            raise MinerUAPIError("Falha ao baixar resultado do MinerU") from exc
        if response.status_code != 200:
            raise MinerUAPIError(f"Falha ao baixar resultado: HTTP {response.status_code}")

        # --- P1: Verificação de Content-Length ---
        content_length = response.headers.get("Content-Length")
        if content_length:
            try:
                total = int(content_length)
                if total > MAX_DOWNLOAD_BYTES:
                    response.close()
                    raise MinerUAPIError(
                        f"Resultado excede o limite de {MAX_DOWNLOAD_BYTES // (1024*1024)} MB "
                        f"({total // (1024*1024)} MB recebido)"
                    )
            except ValueError:
                pass  # Content-Length inválido — Continua com streaming

        if not result_url.lower().endswith(".zip"):
            # --- P6: Streaming para conteúdo não-ZIP ---
            # Lê bytes: sem charset no cabeçalho, decode_unicode devolveria bytes, e
            # para text/* o requests presume ISO-8859-1, o que estraga os acentos.
            chunks: list[bytes] = []
            total_read = 0
            for chunk in response.iter_content(chunk_size=64 * 1024):
                if chunk:
                    total_read += len(chunk)
                    if total_read > MAX_DECOMPRESSED_BYTES:
                        response.close()
                        raise MinerUAPIError(
                            f"Conteúdo excede o limite de {MAX_DECOMPRESSED_BYTES // (1024*1024)} MB"
                        )
                    chunks.append(chunk)
            response.close()
            raw = b"".join(chunks)
            try:
                return raw.decode("utf-8")
            except UnicodeDecodeError:
                return raw.decode(response.encoding or "latin-1", errors="replace")

        # --- P1+P6: ZIP com streaming + verificação de segurança ---
        raw_chunks: list[bytes] = []
        total_read = 0
        for chunk in response.iter_content(chunk_size=64 * 1024):
            if chunk:
                total_read += len(chunk)
                if total_read > MAX_DOWNLOAD_BYTES:
                    response.close()
                    raise MinerUAPIError(
                        f"ZIP excede o limite de download ({MAX_DOWNLOAD_BYTES // (1024*1024)} MB)"
                    )
                raw_chunks.append(chunk)
        response.close()

        raw_zip = b"".join(raw_chunks)
        try:
            with zipfile.ZipFile(BytesIO(raw_zip)) as archive:
                # Verificar número de membros
                if len(archive.namelist()) > MAX_ZIP_MEMBERS:
                    raise MinerUAPIError(
                        f"ZIP contém {len(archive.namelist())} membros "
                        f"(limite: {MAX_ZIP_MEMBERS})"
                    )
                member_name = next(
                    (name for name in archive.namelist() if name.endswith("full.md")),
                    None,
                )
                if not member_name:
                    raise MinerUAPIError("Resultado MinerU não contém full.md")
                # Verificar tamanho descomprimido antes de ler
                member_info = archive.getinfo(member_name)
                if member_info.file_size > MAX_DECOMPRESSED_BYTES:
                    raise MinerUAPIError(
                        f"Arquivo full.md excede o limite de {MAX_DECOMPRESSED_BYTES // (1024*1024)} MB "
                        f"({member_info.file_size // (1024*1024)} MB)"
                    )
                return archive.read(member_name).decode("utf-8")
        except zipfile.BadZipFile as exc:
            raise MinerUAPIError("Resultado MinerU não é um ZIP válido") from exc

    def _convert_range(self, file_path: Path, page_range: str | None = None) -> str:
        task_id, upload_url = self._request_upload_url(file_path, page_range)
        self._upload(file_path, upload_url)
        return self._download(self._wait(task_id))

    def _page_count(self, file_path: Path) -> int:
        try:
            info = subprocess.run(
                ["pdfinfo", "--", str(file_path)],
                capture_output=True, text=True, timeout=10, check=False,
            )
            for line in info.stdout.splitlines():
                if line.startswith("Pages:"):
                    return int(line.partition(":")[2].strip())
        except FileNotFoundError as exc:
            raise MinerUConversionError("pdfinfo é necessário para dividir PDFs grandes") from exc
        raise MinerUConversionError("Não foi possível detectar o número de páginas do PDF")

    def _convert_paginated_pdf(self, file_path: Path) -> str:
        """Converte PDF preservando um marcador inequívoco por página.

        MinerU limita solicitações a faixas de páginas, mas não devolve
        fronteiras de página estáveis no Markdown. Para preservar a origem de
        cada trecho, cada página é enviada individualmente, como um PDF de uma
        página só (o documento inteiro não é reenviado a cada página); os grupos
        de no máximo ``PAGE_LIMIT`` páginas continuam sendo reportados como faixas.
        Até ``PARALLEL_PAGES`` páginas são enviadas ao mesmo tempo; o Markdown
        fica na ordem das páginas.
        """
        total_pages = self._page_count(file_path)
        ranges = [f"{start}-{min(start + self.PAGE_LIMIT - 1, total_pages)}"
                  for start in range(1, total_pages + 1, self.PAGE_LIMIT)]
        parts = []
        with tempfile.TemporaryDirectory(prefix="eraserid-") as workdir, \
                fitz.open(file_path) as source:
            for index, chunk_range in enumerate(ranges, 1):
                start, end = (int(value) for value in chunk_range.split("-", 1))
                self._emit("chunk", current=index, total=len(ranges), page_range=chunk_range)
                # Os arquivos de uma página são gerados aqui, fora das threads:
                # o PyMuPDF não pode ser usado por várias threads ao mesmo tempo.
                page_files = {}
                for page in range(start, end + 1):
                    page_files[page] = Path(workdir) / f"{uuid.uuid4().hex}.pdf"
                    with fitz.open() as single:
                        single.insert_pdf(source, from_page=page - 1, to_page=page - 1)
                        single.save(page_files[page], garbage=4, deflate=True)
                pool = ThreadPoolExecutor(max_workers=self.PARALLEL_PAGES)
                try:
                    futures = {page: pool.submit(self._convert_range, path)
                               for page, path in page_files.items()}
                    for page, future in futures.items():
                        parts.append(f"<!-- PAGE:{page} -->\n\n{future.result()}")
                finally:
                    # Se uma página falhar, as que ainda não começaram não são enviadas.
                    pool.shutdown(wait=True, cancel_futures=True)
                    for path in page_files.values():
                        path.unlink(missing_ok=True)
        return "\n\n---\n\n".join(parts)

    def convert(self, file_path: Path) -> str:
        self._validate_file(file_path)
        self._emit("converting", file=file_path.name)
        if file_path.suffix.lower() == ".pdf" and self._page_count(file_path) > 1:
            return self._convert_paginated_pdf(file_path)
        try:
            markdown = self._convert_range(file_path)
        except MinerUConversionError as exc:
            if file_path.suffix.lower() == ".pdf" and any(term in str(exc).lower() for term in ("limit", "exceed")):
                return self._convert_paginated_pdf(file_path)
            raise
        return "<!-- PAGE:1 -->\n\n" + markdown if file_path.suffix.lower() == ".pdf" else markdown


class MinerUEngine:
    """Adaptador MinerU para o modelo ``DocumentResult`` do aplicativo.

    Antes de qualquer envio, o PDF é tarjado localmente (``redact_pdf``): o
    MinerU recebe apenas a cópia sem dados pessoais. O ``mapping`` do resultado
    (original -> placeholder) contém dados pessoais e fica só no computador.
    """

    def __init__(self, review_callback: ReviewCallback | None = None,
                 include_documents: bool = False, convert_only: bool = False,
                 **client_options) -> None:
        self._review = review_callback
        self._include_documents = include_documents
        # "Só converter" (DECISION-020): o usuário confirmou que o PDF não tem dados
        # pessoais; ele vai sem tarja, só com os metadados limpos.
        self._convert_only = convert_only
        self._client_options = client_options

    @property
    def name(self) -> str:
        return "MinerU"

    @property
    def supported_formats(self) -> set[str]:
        # PDF sempre; DOCX/ODT/DOC só com a opção ligada (padrão: conversão local).
        return {".pdf"} | (set(DOCUMENT_SUFFIXES) if self._include_documents else set())

    def can_convert(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.supported_formats

    def _ask_review(self, request: ReviewRequest) -> ReviewDecision:
        """Revisão obrigatória entre a tarja e o envio (DECISION-017)."""
        if self._review is None:
            raise ReviewRequiredError(
                "Proteção de dados: revisão obrigatória antes do envio ao MinerU. "
                "Nada foi enviado."
            )
        if progress := self._client_options.get("progress_callback"):
            progress("review", {})
        decision = self._review(request)
        if not decision.approved:
            raise ReviewCancelled(
                "Proteção de dados: envio cancelado na revisão; nada foi enviado ao MinerU."
            )
        return decision

    def _reviewed(self, file_path: Path, redaction, workdir: Path):
        decision = self._ask_review(build_review_request(file_path, redaction))
        if decision.changes_redaction:
            # Refaz a tarja a partir do original, com os nomes e áreas marcados.
            redaction = redact_pdf(
                file_path, workdir / f"{uuid.uuid4().hex}.pdf",
                extra_names=decision.extra_names, manual_areas=decision.manual_areas,
                progress=self._client_options.get("progress_callback"),
                ocr_words=redaction.ocr_words,  # o original não mudou: não lê de novo
            )
        return redaction

    def _convert_document(self, file_path: Path, started: float) -> DocumentResult:
        """DOCX/ODT/DOC: tarja no próprio DOCX, revisão e envio (etapa 8)."""
        from src.connectors.local.libreoffice_connector import convert_to_docx

        progress = self._client_options.get("progress_callback")
        if progress:
            progress("redacting", {})
        with tempfile.TemporaryDirectory(prefix="eraserid-") as workdir:
            work = Path(workdir)
            source = (file_path if file_path.suffix.lower() == ".docx"
                      else convert_to_docx(file_path, work / "libreoffice"))
            redaction = redact_docx(source, work / f"{uuid.uuid4().hex}.docx")
            decision = self._ask_review(build_docx_review_request(file_path, redaction))
            if decision.extra_names:
                redaction = redact_docx(source, work / f"{uuid.uuid4().hex}.docx",
                                        extra_names=decision.extra_names)
            content = MinerUClient(**self._client_options).convert(redaction.path)
        return DocumentResult(
            original_path=file_path, content=content, mapping=redaction.mapping,
            metadata={"connector": self.name, "redaction": redaction.summary()},
            metrics=ConversionMetrics(pages_detected=1, pages_processed=1,
                characters_extracted=len(content), lines=content.count("\n") + 1,
                words=len(content.split()), processing_time=time.monotonic() - started,
                method_used=self.name),
        )

    def _convert_unredacted(self, file_path: Path, workdir: Path) -> str:
        """Só converter: envia uma cópia do PDF sem metadados, sem tarja."""
        copy = workdir / f"{uuid.uuid4().hex}.pdf"
        with fitz.open(file_path) as doc:
            if doc.needs_pass:
                raise ValueError("PDF protegido por senha não pode ser convertido.")
            doc.set_metadata({})
            doc.del_xml_metadata()
            doc.save(copy, garbage=4, deflate=True)
        return MinerUClient(**self._client_options).convert(copy)

    def convert(self, file_path: Path) -> DocumentResult:
        if not file_path.is_file():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        started = time.monotonic()
        if file_path.suffix.lower() != ".pdf":
            if not self.can_convert(file_path):
                raise ValueError(f"Formato não suportado pelo envio ao MinerU: {file_path.suffix}")
            return self._convert_document(file_path, started)
        progress = self._client_options.get("progress_callback")
        if self._convert_only:
            logger.info("Só converter: PDF enviado sem tarja, por escolha do usuário")
            with tempfile.TemporaryDirectory(prefix="eraserid-") as workdir:
                content = self._convert_unredacted(file_path, Path(workdir))
            mapping, metadata = {}, {"connector": self.name, "convert_only": True}
        else:
            if progress:
                progress("redacting", {})
            with tempfile.TemporaryDirectory(prefix="eraserid-") as workdir:
                redaction = redact_pdf(file_path, Path(workdir) / f"{uuid.uuid4().hex}.pdf",
                                       progress=progress)
                redaction = self._reviewed(file_path, redaction, Path(workdir))
                content = MinerUClient(**self._client_options).convert(redaction.pdf_path)
            mapping = redaction.mapping
            metadata = {"connector": self.name, "ocr_language": "pt", "ocr_enabled": True,
                        "redaction": redaction.summary()}
        pages = content.count("<!-- PAGE:") or 1
        return DocumentResult(
            original_path=file_path, content=content, mapping=mapping,
            metadata=metadata,
            metrics=ConversionMetrics(pages_detected=pages, pages_processed=pages,
                characters_extracted=len(content), lines=content.count("\n") + 1,
                words=len(content.split()), processing_time=time.monotonic() - started,
                method_used=self.name),
        )
