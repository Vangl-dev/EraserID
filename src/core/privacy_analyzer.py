import re

from src.core.privacy import (
    PrivacyAnalysis,
    PrivacyFinding,
    DataType,
)


class PrivacyAnalyzer:
    PATTERNS = {
        DataType.CPF: re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
        DataType.CNPJ: re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b"),
        DataType.EMAIL: re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        DataType.PHONE: re.compile(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}"),
        DataType.PROCESS: re.compile(r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b"),
        DataType.RG: re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}-?\d\b"),
        DataType.OAB: re.compile(r"\b\d{4,6}/[A-Z]{2}\b"),
        DataType.NIT: re.compile(r"\b\d{3}\.?\d{5}\.?\d{2}-?\d\b"),
        DataType.PIS: re.compile(r"\b\d{3}\.?\d{5}\.?\d{2}-?\d\b"),
        DataType.CNH: re.compile(r"\b\d{3}\.\d{6}\.\d{3}-?\d{2}\b"),
        DataType.PLATE: re.compile(r"\b[A-Z]{3}-?\d[A-Z0-9]\d{2}\b"),
        DataType.IP_ADDRESS: re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b"),
        DataType.BANK_ACCOUNT: re.compile(r"\b\d{4,5}-?\d{1,2}\b"),
    }

    TYPE_LABELS = {
        DataType.CPF: "CPF",
        DataType.CNPJ: "CNPJ",
        DataType.EMAIL: "Email",
        DataType.PHONE: "Telefone",
        DataType.PROCESS: "Processo",
        DataType.RG: "RG",
        DataType.OAB: "OAB",
        DataType.NIT: "NIT",
        DataType.PIS: "PIS",
        DataType.CNH: "CNH",
        DataType.PLATE: "Placa",
        DataType.IP_ADDRESS: "IP",
        DataType.BANK_ACCOUNT: "Conta Bancária",
        DataType.NAME: "Nome",
        DataType.ADDRESS: "Endereço",
    }

    def analyze(self, content: str) -> PrivacyAnalysis:
        findings = []

        for data_type, pattern in self.PATTERNS.items():
            matches = pattern.findall(content)
            if matches:
                findings.append(
                    PrivacyFinding(
                        data_type=data_type,
                        count=len(matches),
                    )
                )

        summary = self._build_summary(findings)
        external_info = self._build_external_info()
        retention_info = self._build_retention_info()

        return PrivacyAnalysis(
            findings=findings,
            summary=summary,
            external_service_info=external_info,
            retention_info=retention_info,
        )

    def _build_summary(self, findings: list[PrivacyFinding]) -> str:
        if not findings:
            return "Nenhum dado pessoal identificado."

        lines = ["Dados identificados no documento:"]
        for f in findings:
            label = self.TYPE_LABELS.get(f.data_type, f.data_type.name)
            dots = "." * max(1, 30 - len(label))
            lines.append(f"  {label}{dots}{f.count}")
        return "\n".join(lines)

    def _build_external_info(self) -> str:
        return (
            "O documento será enviado para processamento em serviço externo."
        )

    def _build_retention_info(self) -> str:
        return (
            "O EraserID não controla a política de privacidade, retenção ou "
            "armazenamento do serviço remoto. O documento original permanecerá "
            "inalterado no seu computador."
        )
