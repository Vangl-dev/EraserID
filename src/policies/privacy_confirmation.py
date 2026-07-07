from typing import Callable

from src.core.interfaces.connector import Connector
from src.core.capabilities import Capability
from src.core.privacy import PrivacyAnalysis


class PrivacyConfirmationPolicy:
    def __init__(self, confirmation_callback: Callable[[dict], bool]):
        self._confirm = confirmation_callback
        self._privacy_analysis = None

    @property
    def name(self) -> str:
        return "Confirmação de Privacidade"

    @property
    def description(self) -> str:
        return "Exige confirmação do usuário antes de envio para serviço externo"

    def evaluate(self, connector: Connector) -> bool:
        if Capability.REMOTE not in connector.capabilities:
            return True
        return True

    def set_privacy_analysis(self, analysis: PrivacyAnalysis):
        self._privacy_analysis = analysis

    def requires_confirmation(self) -> bool:
        return True

    def build_confirmation_data(self, file_name: str) -> dict:
        if self._privacy_analysis is None:
            return {
                "file_name": file_name,
                "summary": "Nenhum dado pessoal identificado.",
                "external_service_info": "",
                "retention_info": "",
                "findings": [],
            }

        return {
            "file_name": file_name,
            "summary": self._privacy_analysis.summary,
            "external_service_info": self._privacy_analysis.external_service_info,
            "retention_info": self._privacy_analysis.retention_info,
            "findings": [
                {"type": f.data_type.name, "count": f.count}
                for f in self._privacy_analysis.findings
            ],
        }

    def confirm(self, file_name: str) -> bool:
        data = self.build_confirmation_data(file_name)
        return self._confirm(data)
