import re

CPF = re.compile(
    r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"
)

EMAIL = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

TELEFONE = re.compile(
    r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}"
)

CNPJ = re.compile(
    r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}\s*-?\s*\d{2}\b"
)
PROCESSO = re.compile(
    r"\b\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}\b"
)
