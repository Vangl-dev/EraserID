from pathlib import Path

import pytest

from src.engines.mineru_engine import MinerUEngine


class TestMinerUEngine:
    def test_name(self):
        engine = MinerUEngine()
        assert engine.name == "MinerU"

    def test_supported_formats(self):
        engine = MinerUEngine()
        assert ".pdf" in engine.supported_formats

    def test_can_convert_pdf(self):
        engine = MinerUEngine()
        assert engine.can_convert(Path("test.pdf")) is True

    def test_convert_validates_missing_file_before_api_call(self):
        engine = MinerUEngine()
        with pytest.raises(FileNotFoundError):
            engine.convert(Path("test.pdf"))
