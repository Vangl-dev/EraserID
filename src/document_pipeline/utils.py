"""
Utilitários reutilizáveis para a pipeline EraserID.

Fornece funções para:
- Leitura de variáveis de ambiente (.env)
- Leitura e escrita de arquivos
- Configuração de logging
- Funções auxiliares gerais
"""

import logging
import os
import sys
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configura e retorna o logger principal do projeto.

    Args:
        level: Nível de logging (padrão: INFO).

    Returns:
        Logger configurado com formato padrão.
    """
    logger = logging.getLogger("eraserid")

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setLevel(level)

        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(level)
    return logger


logger = setup_logging()


def load_env(env_path: Optional[Path] = None) -> dict[str, str]:
    """Carrega variáveis de ambiente do arquivo .env.

    Args:
        env_path: Caminho opcional para o arquivo .env.
                  Se não informado, busca no diretório atual e pais.

    Returns:
        Dicionário com as variáveis de ambiente carregadas.
    """
    if env_path:
        load_dotenv(env_path, override=False)
    else:
        load_dotenv(override=False)

    return dict(os.environ)


def get_env(key: str, default: Optional[str] = None, required: bool = False) -> str:
    """Obtém uma variável de ambiente.

    Args:
        key: Nome da variável de ambiente.
        default: Valor padrão caso a variável não exista.
        required: Se True, levanta ValueError quando a variável não existe.

    Returns:
        Valor da variável de ambiente.

    Raises:
        ValueError: Se required=True e a variável não existe.
    """
    value = os.environ.get(key, default)

    if required and not value:
        raise ValueError(f"Variável de ambiente obrigatória não encontrada: {key}")

    return value or ""


def read_file(file_path: Path) -> str:
    """Lê o conteúdo completo de um arquivo.

    Args:
        file_path: Caminho do arquivo a ser lido.

    Returns:
        Conteúdo do arquivo como string.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
        PermissionError: Se não houver permissão de leitura.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")

    logger.debug("Lendo arquivo: %s", file_path)
    return file_path.read_text(encoding="utf-8")


def write_file(file_path: Path, content: str, create_dirs: bool = True) -> None:
    """Escreve conteúdo em um arquivo.

    Args:
        file_path: Caminho do arquivo a ser escrito.
        content: Conteúdo a ser gravado.
        create_dirs: Se True, cria diretórios pais se não existirem.

    Raises:
        PermissionError: Se não houver permissão de escrita.
    """
    if create_dirs:
        file_path.parent.mkdir(parents=True, exist_ok=True)

    logger.debug("Escrevendo arquivo: %s", file_path)
    file_path.write_text(content, encoding="utf-8")


def ensure_directory(dir_path: Path) -> Path:
    """Garante que um diretório exista, criando-o se necessário.

    Args:
        dir_path: Caminho do diretório.

    Returns:
        Caminho do diretório (Path).
    """
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def get_file_extension(file_path: Path) -> str:
    """Retorna a extensão de um arquivo em minúsculas.

    Args:
        file_path: Caminho do arquivo.

    Returns:
        Extensão do arquivo (ex: '.pdf', '.md').
    """
    return file_path.suffix.lower()


def format_file_size(size_bytes: int) -> str:
    """Formata tamanho de arquivo em formato legível.

    Args:
        size_bytes: Tamanho em bytes.

    Returns:
        String formatada (ex: '1.5 MB').
    """
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def sanitize_filename(filename: str) -> str:
    """Remove caracteres perigosos de um nome de arquivo.

    Args:
        filename: Nome original do arquivo.

    Returns:
        Nome sanitizado seguro para uso em sistema de arquivos.
    """
    dangerous_chars = '<>:"/\\|?*'
    result = filename
    for char in dangerous_chars:
        result = result.replace(char, "_")
    return result.strip()


def resolve_output_directory(input_file: Path) -> Path:
    """Resolve o diretório de saída para os arquivos gerados.

    Regras:
    - Se OUTPUT_DIRECTORY estiver configurado e não vazio, usa esse diretório.
    - Caso contrário, usa a mesma pasta do documento de entrada.

    Args:
        input_file: Caminho do arquivo de entrada.

    Returns:
        Path do diretório de saída (criado se necessário).
    """
    output_dir_str = get_env("OUTPUT_DIRECTORY")

    if output_dir_str and output_dir_str.strip():
        output_dir = Path(output_dir_str)
    else:
        output_dir = input_file.parent

    output_dir.mkdir(parents=True, exist_ok=True)
    logger.debug("Diretório de saída: %s", output_dir)
    return output_dir


def get_output_path(input_file: Path, suffix: str, extension: str = ".md") -> Path:
    """Gera o caminho completo para um arquivo de saída.

    Args:
        input_file: Caminho do arquivo de entrada.
        suffix: Sufixo a adicionar ao nome (ex: '_anon', '_validation').
        extension: Extensão do arquivo de saída (padrão: '.md').

    Returns:
        Path completo do arquivo de saída.
    """
    output_dir = resolve_output_directory(input_file)
    stem = input_file.stem
    output_name = f"{stem}{suffix}{extension}"
    return output_dir / output_name
