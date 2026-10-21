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
        nargs="+",
        metavar="arquivo",
        help="Arquivo(s) a processar.",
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


def _process_markdown(file_path: Path, output_dir: Path) -> None:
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
    })

    _print_result(file_path, output_dir, "markdown")


def _process_anonymize(file_path: Path, output_dir: Path, event_callback=None) -> None:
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
    }

    service.process_file(file_path, "anonymization", config)

    _print_result(file_path, output_dir, "anonymize")


def run(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if getattr(args, "gui", False):
        from ui.progress_window import main as gui_main

        filtered = [a for a in (argv or sys.argv[1:]) if a != "--gui"]
        return gui_main(filtered)

    _setup_logging(args.verbose)

    files = [Path(f).resolve() for f in args.files]

    for f in files:
        if not f.is_file():
            print(f"Erro: arquivo não encontrado: {f}", file=sys.stderr)
            return 1

    output_dir = Path(args.output).resolve() if args.output else None

    start = time.monotonic()

    for f in files:
        file_output = output_dir or f.parent

        try:
            if args.markdown:
                _process_markdown(f, file_output)
            else:
                _process_anonymize(f, file_output)
        except KeyboardInterrupt:
            print("\nCancelado.", file=sys.stderr)
            return 130
        except Exception as exc:
            print(f"Erro ao processar {f.name}: {exc}", file=sys.stderr)
            return 1

    elapsed = time.monotonic() - start
    if len(files) > 1:
        print(f"\nTotal: {len(files)} arquivo(s) em {elapsed:.1f}s")

    return 0


def main() -> None:
    sys.exit(run())


if __name__ == "__main__":
    main()
