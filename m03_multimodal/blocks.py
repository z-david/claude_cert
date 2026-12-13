"""m03 part 1: build IMAGE and DOCUMENT content blocks from files.

Content in a user message doesn't have to be a str. It can be a LIST of
blocks: images, documents (PDF or plain text) and text, in any mix.

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   Path(path).suffix.lower()    ".PNG" -> ".png" (the file extension)
#   open(path, "rb")             "rb" = read BYTES (images/PDFs are not text)
#   base64.standard_b64encode(raw_bytes).decode("utf-8")
#                                bytes -> base64 text the JSON body can carry.
#                                (NOT base64.encodebytes: that adds newlines,
#                                 and the API rejects base64 with newlines.)
#   A dict used as a lookup table:  {".png": "image/png", ...}.get(suffix)
#
# API SHAPES (plain dicts you put in a message's "content" list)
#
#   image (base64):
#     {"type": "image",
#      "source": {"type": "base64", "media_type": "image/png", "data": "<b64>"}}
#   image (url):
#     {"type": "image", "source": {"type": "url", "url": "https://..."}}
#   PDF (base64):
#     {"type": "document",
#      "source": {"type": "base64", "media_type": "application/pdf", "data": "<b64>"},
#      "title": "optional name", "citations": {"enabled": True}}   # last two optional
#   plain-text document:
#     {"type": "document",
#      "source": {"type": "text", "media_type": "text/plain", "data": "the text"},
#      "title": "...", "citations": {"enabled": True}}
#   text:
#     {"type": "text", "text": "Extract the expense from the receipt above."}
#   Files API (upload once, reuse by id; know it for the exam, not needed here):
#     {"type": "document", "source": {"type": "file", "file_id": "file_..."}}
#
# Allowed image media types: image/jpeg, image/png, image/gif, image/webp.
# media_type MUST match the real bytes. A .jpg sent as image/png is a 400.
# ---------------------------------------------------------------------------
"""
import base64
from pathlib import Path

from config import log


def guess_media_type(path):
    """Return the media type for a file from its extension.

    Contract:
        "a.png" -> "image/png"     "a.JPG" / "a.jpeg" -> "image/jpeg"
        "a.gif" -> "image/gif"     "a.webp"           -> "image/webp"
        "a.pdf" -> "application/pdf"
        "a.txt" / "a.md" -> "text/plain"
        "a.docx" -> raise ValueError("unsupported file type: .docx")

    How I'd approach it: a dict from suffix to type, then `.get()` and an `if`.
    """
    raise NotImplementedError("TODO m03: guess_media_type")


def encode_file(path):
    """Read a file's bytes and return them as a base64 str (no newlines).

    Contract:
        encode_file("r01_coffee.png") -> "iVBORw0KGgo..."  (a str, not bytes)

    How I'd approach it:
        with open(path, "rb") as f:
            raw = f.read()
        return base64.standard_b64encode(raw).decode("utf-8")
    """
    raise NotImplementedError("TODO m03: encode_file")


def image_block(path):
    """Return a base64 image block for an image file (see API SHAPES).

    Use guess_media_type() and encode_file(). Log the file name and size
    (`Path(path).stat().st_size` bytes) at DEBUG level.
    """
    raise NotImplementedError("TODO m03: image_block")


def pdf_block(path, title=None, citations=False):
    """Return a base64 PDF document block.

    Contract:
        pdf_block("folio.pdf")                     -> no "title" or "citations" keys
        pdf_block("folio.pdf", "Hotel folio", True) -> adds "title": "Hotel folio",
                                                       "citations": {"enabled": True}

    How I'd approach it: build the basic dict, then
        if title: block["title"] = title
        if citations: block["citations"] = {"enabled": True}
    """
    raise NotImplementedError("TODO m03: pdf_block")


def text_document_block(text, title=None, citations=False):
    """Return a plain-text DOCUMENT block (not a text block!).

    Why a document and not a text block: documents can carry citations and a
    title. m08 uses this for the policy, so answers can quote it.
    Same optional keys as pdf_block.
    """
    raise NotImplementedError("TODO m03: text_document_block")


def file_to_block(path):
    """Pick the right block for any receipt file.

    Contract:
        .png/.jpg/.jpeg/.gif/.webp -> image_block(path)
        .pdf                       -> pdf_block(path, title=<file name>)
        .txt/.md                   -> text_document_block(<file text>, title=<file name>)
        anything else              -> ValueError (comes from guess_media_type)

    How I'd approach it: `media_type = guess_media_type(path)`, then
    `if media_type.startswith("image/"):`, `elif` for the PDF, `elif` for text.
    """
    raise NotImplementedError("TODO m03: file_to_block")
