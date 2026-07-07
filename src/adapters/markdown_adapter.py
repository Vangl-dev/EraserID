from pathlib import Path

from src.core.models.document import DocumentResult


class MarkdownAdapter:
    def normalize(self, result: DocumentResult) -> str:
        return result.content

    def save(self, content: str, original_path: Path, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        destino = output_dir / f"{original_path.stem}.md"
        destino.write_text(content, encoding="utf-8")
        return destino

    def save_anonymized(
        self, content: str, original_path: Path, output_dir: Path
    ) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        destino = output_dir / f"{original_path.stem}_anon.md"
        destino.write_text(content, encoding="utf-8")
        return destino
