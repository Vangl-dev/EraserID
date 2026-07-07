from dataclasses import dataclass
from enum import Enum, auto


class DataType(Enum):
    CPF = auto()
    CNPJ = auto()
    EMAIL = auto()
    PHONE = auto()
    PROCESS = auto()
    NAME = auto()
    ADDRESS = auto()
    RG = auto()
    OAB = auto()
    NIT = auto()
    PIS = auto()
    CNH = auto()
    PLATE = auto()
    IP_ADDRESS = auto()
    BANK_ACCOUNT = auto()
    OTHER = auto()


@dataclass(frozen=True)
class PrivacyFinding:
    data_type: DataType
    count: int


@dataclass(frozen=True)
class PrivacyAnalysis:
    findings: list[PrivacyFinding]
    summary: str
    external_service_info: str
    retention_info: str
