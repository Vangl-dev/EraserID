from anonymizer.patterns import (
    CPF,
    CNPJ,
    EMAIL,
    TELEFONE,
    PROCESSO,
)


def anonimizar(texto):
    mapa = {}

    contador = {
    "CPF": 1,
    "CNPJ": 1,
    "EMAIL": 1,
    "TELEFONE": 1,
    "PROCESSO": 1,
}

    def substituir(regex, prefixo, texto):
        def repl(match):
            valor = match.group()

            chave = f"{prefixo}_{contador[prefixo]:03d}"

            contador[prefixo] += 1

            mapa[chave] = valor

            return f"[{chave}]"

        return regex.sub(repl, texto)

    texto = substituir(PROCESSO, "PROCESSO", texto)

    texto = substituir(CPF, "CPF", texto)
    texto = substituir(CNPJ, "CNPJ", texto)
    texto = substituir(EMAIL, "EMAIL", texto)
    texto = substituir(TELEFONE, "TELEFONE", texto)
    return texto, mapa
