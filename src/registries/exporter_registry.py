from src.core.interfaces.exporter import Exporter


class ExporterRegistry:
    def __init__(self):
        self._exporters: dict[str, Exporter] = {}

    def register(self, name: str, exporter: Exporter) -> None:
        self._exporters[name] = exporter

    def get(self, name: str) -> Exporter:
        return self._exporters[name]

    def list_all(self) -> dict[str, Exporter]:
        return dict(self._exporters)
