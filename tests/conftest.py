import pytest
from pathlib import Path


FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_txt():
    return FIXTURES_DIR / "sample.txt"


@pytest.fixture
def temp_output(tmp_path):
    return tmp_path / "output"
