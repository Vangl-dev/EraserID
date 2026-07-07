
from src.core.capabilities import Capability


class TestCapability:
    def test_markdown(self):
        assert Capability.MARKDOWN.value > 0

    def test_pdf(self):
        assert Capability.PDF.value > 0

    def test_flags_are_distinct(self):
        assert Capability.MARKDOWN != Capability.PDF
        assert Capability.OCR_BASIC != Capability.OCR_ADVANCED

    def test_flag_combination(self):
        caps = {Capability.MARKDOWN, Capability.PDF}
        assert Capability.MARKDOWN in caps
        assert Capability.PDF in caps
        assert Capability.OCR_BASIC not in caps
