from pathlib import Path

from PySide6.QtCore import (
    QThread,
    Signal,
)

from processors.processor import (
    processar_arquivo,
)


class WorkerArquivo(QThread):

    resultado = Signal(dict)
    erro = Signal(str)

    def __init__(
        self,
        arquivo,
        gerar_md,
        gerar_anon,
        gerar_yaml,
        pasta_saida,
    ):
        super().__init__()

        self.arquivo = arquivo
        self.gerar_md = gerar_md
        self.gerar_anon = gerar_anon
        self.gerar_yaml = gerar_yaml
        self.pasta_saida = pasta_saida

    def run(self):
        try:
            resultado = processar_arquivo(
                self.arquivo,
                gerar_md=self.gerar_md,
                gerar_anon=self.gerar_anon,
                gerar_yaml=self.gerar_yaml,
                pasta_saida=self.pasta_saida,
            )

            self.resultado.emit(resultado)

        except Exception as e:
            self.erro.emit(str(e))


class WorkerPasta(QThread):

    progresso = Signal(int, int, str)
    resultado = Signal(dict)
    erro = Signal(str)

    def __init__(
        self,
        pasta,
        gerar_md,
        gerar_anon,
        gerar_yaml,
        pasta_saida,
    ):
        super().__init__()

        self.pasta = pasta
        self.gerar_md = gerar_md
        self.gerar_anon = gerar_anon
        self.gerar_yaml = gerar_yaml
        self.pasta_saida = pasta_saida

    def run(self):
        try:
            pasta = Path(self.pasta)

            extensoes = {
                ".pdf",
                ".docx",
                ".odt",
                ".txt",
                ".html",
                ".htm",
            }

            arquivos = sorted(
                f
                for f in pasta.rglob("*")
                if f.is_file()
                and f.suffix.lower()
                in extensoes
            )

            total = len(arquivos)
            processados = 0
            erros = 0

            for i, arquivo in enumerate(
                arquivos, 1
            ):
                self.progresso.emit(
                    i,
                    total,
                    arquivo.name,
                )

                try:
                    processar_arquivo(
                        str(arquivo),
                        gerar_md=self.gerar_md,
                        gerar_anon=self.gerar_anon,
                        gerar_yaml=self.gerar_yaml,
                        pasta_saida=self.pasta_saida,
                    )

                    processados += 1

                except Exception as e:
                    print(
                        f"Erro ao processar "
                        f"{arquivo}: {e}"
                    )

                    erros += 1

            self.resultado.emit(
                {
                    "processados": processados,
                    "erros": erros,
                }
            )

        except Exception as e:
            self.erro.emit(str(e))


class WorkerLote(QThread):

    progresso = Signal(int, int, str)
    resultado = Signal(dict)
    erro = Signal(str)

    def __init__(
        self,
        arquivos,
        gerar_md,
        gerar_anon,
        gerar_yaml,
        pasta_saida,
    ):
        super().__init__()

        self.arquivos = arquivos
        self.gerar_md = gerar_md
        self.gerar_anon = gerar_anon
        self.gerar_yaml = gerar_yaml
        self.pasta_saida = pasta_saida

    def run(self):
        try:
            total = len(self.arquivos)
            processados = 0
            erros = 0

            for i, arquivo in enumerate(
                self.arquivos, 1
            ):
                self.progresso.emit(
                    i,
                    total,
                    Path(arquivo).name,
                )

                try:
                    processar_arquivo(
                        arquivo,
                        gerar_md=self.gerar_md,
                        gerar_anon=self.gerar_anon,
                        gerar_yaml=self.gerar_yaml,
                        pasta_saida=self.pasta_saida,
                    )

                    processados += 1

                except Exception as e:
                    print(
                        f"Erro ao processar "
                        f"{arquivo}: {e}"
                    )

                    erros += 1

            self.resultado.emit(
                {
                    "processados": processados,
                    "erros": erros,
                }
            )

        except Exception as e:
            self.erro.emit(str(e))
