from pathlib import Path


class Settings:
    def __init__(self):
        self.output_dir = Path.home() / "Documentos" / "EraserID"
        self.default_workflow = "conversion"
        self.export_markdown = True
        self.export_anonymized = True
        self.export_yaml = True

    def ensure_output_dir(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
