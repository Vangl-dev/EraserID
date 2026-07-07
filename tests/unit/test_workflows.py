
from src.core.capabilities import Capability
from src.workflows.conversion import ConversionWorkflow
from src.workflows.anonymization import AnonymizationWorkflow
from src.workflows.ocr import OCRWorkflow


class TestConversionWorkflow:
    def test_name(self):
        wf = ConversionWorkflow()
        assert wf.name == "conversion"

    def test_required_capabilities(self):
        wf = ConversionWorkflow()
        assert Capability.MARKDOWN in wf.required_capabilities

    def test_description(self):
        wf = ConversionWorkflow()
        assert len(wf.description) > 0


class TestAnonymizationWorkflow:
    def test_name(self):
        wf = AnonymizationWorkflow()
        assert wf.name == "anonymization"

    def test_required_capabilities(self):
        wf = AnonymizationWorkflow()
        assert Capability.MARKDOWN in wf.required_capabilities
        assert Capability.ANONYMIZATION in wf.required_capabilities


class TestOCRWorkflow:
    def test_name(self):
        wf = OCRWorkflow()
        assert wf.name == "ocr"

    def test_required_capabilities(self):
        wf = OCRWorkflow()
        assert Capability.OCR_ADVANCED in wf.required_capabilities
        assert Capability.MARKDOWN in wf.required_capabilities
