from src.core.interfaces.connector import Connector
from src.core.privacy_analyzer import PrivacyAnalyzer


class PrivacyAnalysisPolicy:
    def __init__(self):
        self._analyzer = PrivacyAnalyzer()
        self._last_analysis = None

    @property
    def name(self) -> str:
        return "Análise de Privacidade"

    @property
    def description(self) -> str:
        return "Analisa dados pessoais antes de envio para serviço externo"

    def evaluate(self, connector: Connector) -> bool:
        return True

    def analyze_content(self, content: str):
        self._last_analysis = self._analyzer.analyze(content)
        return self._last_analysis

    def get_last_analysis(self):
        return self._last_analysis
