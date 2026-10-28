#!/usr/bin/env python3
"""EraserID CLI - Processamento de documentos com anonimização de dados sensíveis."""

import argparse
import logging
import sys
import time
from pathlib import Path


VERSION = "1.0.0"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="eraserid",
        description="EraserID — Conversão e anonimização de documentos.",
    )
    parser.add_argument(
        "files",
        nargs="*",
        metavar="arquivo",
        help="Arquivo(s) a processar.",
    )
    parser.add_argument(
        "--restaurar",
        metavar="RESPOSTA",
        default=None,
        help="Trocar os placeholders da resposta da IA pelos dados reais (use com --mapa).",
    )
    parser.add_argument(
        "--mapa",
        metavar="MAPA.yml",
        default=None,
        help="Mapa do documento (_mapa.yml, gerado com a opção YAML).",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--markdown",
        action="store_true",
        default=False,
        help="Apenas converter para Markdown (sem anonimização).",
    )
    mode.add_argument(
        "--anonymize",
        action="store_true",
        default=False,
        help="Converter, normalizar, anonimizar e validar (comportamento padrão).",
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default=None,
        help="Diretório de saída (padrão: junto ao arquivo de origem).",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        default=False,
        help="Saída detalhada.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {VERSION}",
    )
    parser.add_argument(
        "--confirmar",
        action="store_true",
        default=False,
        help="Enviar o PDF tarjado ao MinerU. Sem esta opção, só mostra a revisão.",
    )
    parser.add_argument(
        "--tarjar",
        action="append",
        default=[],
        metavar="TEXTO",
        help="Tarjar também este nome antes do envio (pode repetir).",
    )
    parser.add_argument(
        "--diagnostico",
        metavar="PDF",
        default=None,
        help="Explicar por que a tarja de um PDF falhou, sem mostrar dados pessoais.",
    )
    parser.add_argument(
        "--mineru-docx",
        action="store_true",
        default=False,
        help="Enviar também DOCX/ODT/DOC ao MinerU (tarjados e revisados). Padrão: conversão local.",
    )
    parser.add_argument(
        "--so-converter",
        action="store_true",
        default=False,
        help="PDF sem dados pessoais: enviar ao MinerU sem tarja e gerar só o Markdown "
             "(exige --confirmar).",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        default=False,
        help="Abrir janela de progresso (Dolphin Service Menu).",
    )
    return parser


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.WARNING
    logging.basicConfig(
        level=level,
        format="%(message)s",
    )


def _print_result(file_path: Path, output_dir: Path, mode: str) -> None:
    stem = file_path.stem
    md_path = output_dir / f"{stem}.md"
    anon_path = output_dir / f"{stem}_anon.md"
    val_path = output_dir / f"{stem}_validation.json"

    print(f"\nConcluído.")
    if md_path.exists():
        print(f"  Markdown:      {md_path}")
    if mode != "markdown" and anon_path.exists():
        print(f"  Anonimizado:   {anon_path}")
    if mode != "markdown" and val_path.exists():
        print(f"  Validação:     {val_path}")


# Código de saída quando a revisão mostrou o PDF e nada foi enviado.
EXIT_AWAITING_CONFIRMATION = 3


def _review_callback(confirm: bool, extra_names: list[str]):
    """Revisão no terminal: mostra o que foi tarjado e as suspeitas antes do envio."""
    from src.document_pipeline.review import ReviewDecision

    def review(request):
        by_type = request.summary.get("by_type", {})
        tarjados = ", ".join(f"{count} {kind}" for kind, count in by_type.items()) or "nada"
        print(f"\nRevisão de {request.source.name} antes do envio ao MinerU")
        print(f"  Tarjados: {tarjados}")
        if request.candidates:
            print("  Possíveis nomes não confirmados (use --tarjar \"TEXTO\" para tarjar):")
            for candidate in request.candidates:
                pages = ", ".join(map(str, candidate.pages))
                print(f"    - {candidate.text}  (pág. {pages})" if pages else f"    - {candidate.text}")
        if request.summary.get("images_removed"):
            print(f"  Imagens removidas do DOCX antes do envio: {request.summary['images_removed']}")
        if request.ocr_pages:
            pages = ", ".join(map(str, request.ocr_pages))
            print(f"  Páginas digitalizadas, lidas por OCR: {pages}")
            print("    O OCR pode errar letras e deixar um dado sem tarja; confira com atenção.")
        if request.image_pages:
            pages = ", ".join(map(str, request.image_pages))
            print(f"  Páginas com imagem (assinatura, carimbo, foto): {pages}")
            print("    A CLI não tarja áreas; para isso, use a janela do EraserID.")
        if not confirm:
            return ReviewDecision.cancel()
        return ReviewDecision.approve(extra_names=extra_names)

    return review


def _process_convert_only(file_path: Path, output_dir: Path) -> None:
    """PDF sem dados pessoais, confirmado com --confirmar: vai sem tarja (DECISION-020)."""
    from src.bootstrap import create_services

    print(f"Processando: {file_path.name}")
    print("Modo: só converter (sem tarja, sem anonimização)")

    create_services().process_file(file_path, "conversion", {
        "conversion_engine": "mineru",
        "convert_only": True,
        "exports": {"markdown": True, "anonymized": False},
        "output_path": output_dir,
    })

    _print_result(file_path, output_dir, "markdown")


def _process_markdown(file_path: Path, output_dir: Path, review_callback=None,
                      mineru_documents: bool = False) -> None:
    """Gera só o Markdown original, pelo mesmo pipeline do modo anonimizar.

    PDF passa pela tarja antes do MinerU; outros formatos são convertidos
    localmente (SEC-010).
    """
    from src.bootstrap import create_services

    print(f"Processando: {file_path.name}")
    print("Motor: MinerU (PDF, após tarja) ou conversão local")
    print("Modo: markdown")

    create_services().process_file(file_path, "conversion", {
        "conversion_engine": "mineru",
        "exports": {"markdown": True, "anonymized": False},
        "output_path": output_dir,
        "review_callback": review_callback,
        "mineru_documents": mineru_documents,
    })

    _print_result(file_path, output_dir, "markdown")


def _process_anonymize(file_path: Path, output_dir: Path, event_callback=None,
                       review_callback=None, mineru_documents: bool = False) -> None:
    from src.bootstrap import create_services
    from src.services.event_bus import EventType

    service = create_services()

    if event_callback:
        service._events.subscribe(EventType.PROGRESS_UPDATED, event_callback)

    print(f"Processando: {file_path.name}")
    print("Motor: MinerU")
    print("Modo: anonimizar")

    config = {
        "conversion_engine": "mineru",
        "exports": {"markdown": True, "anonymized": True},
        "diagnostics": True,  # grava o _validation.json
        "output_path": output_dir,
        "review_callback": review_callback,
        "mineru_documents": mineru_documents,
    }

    service.process_file(file_path, "anonymization", config)

    _print_result(file_path, output_dir, "anonymize")


def _restore(answer: Path, mapping_path: str | None, output: str | None) -> int:
    """Grava a resposta da IA com os dados reais, só no computador (etapa 6)."""
    from src.document_pipeline.restore import load_mapping, restore_ai_answer

    if not mapping_path:
        print("Erro: --restaurar precisa de --mapa documento_mapa.yml", file=sys.stderr)
        return 1
    try:
        mapping = load_mapping(Path(mapping_path))
        restored = restore_ai_answer(answer.read_text(encoding="utf-8"), mapping)
    except (OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    folder = Path(output) if output else answer.parent
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / f"{answer.stem}_restaurada{answer.suffix or '.md'}"
    destination.write_text(restored, encoding="utf-8")
    print(f"Resposta com os dados reais: {destination}")
    print("Este arquivo contém dados pessoais: guarde-o só no computador.")
    return 0


def _diagnose(pdf: Path) -> int:
    """Relatório da tarja sem dados pessoais (letras viram x/X, dígitos viram 9)."""
    import json

    from src.document_pipeline.diagnose import diagnose_pdf

    if not pdf.is_file():
        print(f"Erro: arquivo não encontrado: {pdf}", file=sys.stderr)
        return 1
    report = diagnose_pdf(pdf)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print("\nEste relatório não contém dados pessoais: letras viram x/X e dígitos viram 9. "
          "Nada foi enviado ao MinerU.")
    return 0


def run(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if getattr(args, "gui", False):
        from ui.progress_window import main as gui_main

        filtered = [a for a in (argv or sys.argv[1:]) if a != "--gui"]
        return gui_main(filtered)

    _setup_logging(args.verbose)

    if args.restaurar:
        return _restore(Path(args.restaurar), args.mapa, args.output)
    if args.diagnostico:
        return _diagnose(Path(args.diagnostico))
    if not args.files:
        parser.error("informe ao menos um arquivo, ou --restaurar com --mapa")

    files = [Path(f).resolve() for f in args.files]

    for f in files:
        if not f.is_file():
            print(f"Erro: arquivo não encontrado: {f}", file=sys.stderr)
            return 1

    output_dir = Path(args.output).resolve() if args.output else None

    if args.so_converter:
        if not args.confirmar:
            print("--so-converter envia o PDF sem tarja. Confirme que ele não tem dados "
                  "pessoais rodando de novo com --confirmar. Nada foi enviado.")
            return EXIT_AWAITING_CONFIRMATION
        if any(f.suffix.lower() != ".pdf" for f in files):
            print("Erro: --so-converter aceita só PDF.", file=sys.stderr)
            return 1

    from src.document_pipeline.review import ReviewCancelled

    start = time.monotonic()
    review = _review_callback(args.confirmar, args.tarjar)
    awaiting = []

    for f in files:
        file_output = output_dir or f.parent

        try:
            if args.so_converter:
                _process_convert_only(f, file_output)
            elif args.markdown:
                _process_markdown(f, file_output, review_callback=review,
                                  mineru_documents=args.mineru_docx)
            else:
                _process_anonymize(f, file_output, review_callback=review,
                                   mineru_documents=args.mineru_docx)
        except ReviewCancelled:
            awaiting.append(f.name)
        except KeyboardInterrupt:
            print("\nCancelado.", file=sys.stderr)
            return 130
        except Exception as exc:
            print(f"Erro ao processar {f.name}: {exc}", file=sys.stderr)
            return 1

    elapsed = time.monotonic() - start
    if len(files) > 1:
        print(f"\nTotal: {len(files)} arquivo(s) em {elapsed:.1f}s")

    if awaiting:
        print(f"\nNada foi enviado ao MinerU ({', '.join(awaiting)}). Confira a revisão acima e "
              "rode de novo com --confirmar (e --tarjar \"TEXTO\" para cada nome a tarjar).")
        return EXIT_AWAITING_CONFIRMATION
    return 0


def main() -> None:
    sys.exit(run())


if __name__ == "__main__":
    main()
