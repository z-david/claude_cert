"""Content blocks for receipt files (multimodal)."""
import base64
from pathlib import Path

from config import log


def _b64(path):
    return base64.standard_b64encode(Path(path).read_bytes()).decode("utf-8")


def image_block(path):
    log.debug("image block for %s (%d bytes)", path, Path(path).stat().st_size)
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": "image/png", "data": _b64(path)},
    }


def pdf_block(path):
    return {
        "type": "document",
        "source": {"type": "base64", "media_type": "application/pdf", "data": _b64(path)},
        "title": Path(path).name,
    }


def text_document_block(path):
    return {
        "type": "document",
        "source": {"type": "text", "media_type": "text/plain",
                   "data": Path(path).read_text(encoding="utf-8")},
        "title": Path(path).name,
    }


def file_blocks(path):
    """Return the content list for one receipt: the file first, then the instruction."""
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        block = pdf_block(path)
    elif suffix in (".txt", ".md"):
        block = text_document_block(path)
    else:
        block = image_block(path)
    return [block, {"type": "text", "text": "Record the expense on this receipt."}]
