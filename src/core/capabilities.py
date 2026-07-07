from enum import Flag, auto


class Capability(Flag):
    MARKDOWN = auto()
    TEXT_EXTRACTION = auto()

    OCR_BASIC = auto()
    OCR_ADVANCED = auto()

    LAYOUT = auto()
    TABLES = auto()
    IMAGES = auto()

    ANONYMIZATION = auto()

    BATCH = auto()
    ASYNC = auto()
    REMOTE = auto()

    PDF = auto()
    DOCX = auto()
    ODT = auto()
    TXT = auto()
    HTML = auto()
    IMAGE = auto()
