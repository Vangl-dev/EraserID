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

            substituto = f"[{chave}]"

            if match.start() > 0:
                char_antes = texto[match.start() - 1]
                if char_antes not in (" ", "\n", "\t", "(", "["):
                    substituto = " " + substituto

            if match.end() < len(texto):
                char_depois = texto[match.end()]
                if char_depois not in (" ", "\n", "\t", ")", "]", ".", ",", ";", ":", "!", "?"):
                    substituto = substituto + " "

            return substituto

        return regex.sub(repl, texto)

    texto = substituir(PROCESSO, "PROCESSO", texto)

    texto = substituir(CPF, "CPF", texto)
    texto = substituir(CNPJ, "CNPJ", texto)
    texto = substituir(EMAIL, "EMAIL", texto)
    texto = substituir(TELEFONE, "TELEFONE", texto)
    return texto, mapa
