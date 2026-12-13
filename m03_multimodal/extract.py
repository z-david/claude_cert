"""m03 part 2: extract expenses from IMAGES and PDFs, and get CITED answers.

Reuses:
  m02 structured_system_prompt() + expense_input_schema()   same rules, same schema
  m01 get_text() + validate_expense()                       same parsing and checking

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   A list literal of blocks:  [file_to_block(path), {"type": "text", "text": "..."}]
#   getattr(obj, "name", None)  read an attribute that might not exist.
#   Building a list of small dicts from SDK objects (for printing/testing).
#
# API SHAPE: a citation inside a text block (when citations are enabled)
#
#   response.content -> [thinking, TextBlock(text="The room rate was ",
#                                           citations=None),
#                        TextBlock(text="245.00 GBP per night",
#                                  citations=[CitationPageLocation(
#                                      type="page_location", cited_text="Room rate 245.00 GBP",
#                                      document_index=0, document_title="Hotel folio",
#                                      start_page_number=1, end_page_number=2)]), ...]
#   For a text document the citation type is "char_location", with
#   start_char_index / end_char_index instead of page numbers.
#
#   Citations can't be combined with output_config.format (that's a 400), so
#   ask_with_citations does NOT use structured output.
# ---------------------------------------------------------------------------
"""
import json

from config import MAX_TOKENS, MODEL, log, log_response
from m01_prompt.extract import get_text, validate_expense
from m02_tools.schemas import expense_input_schema
from m02_tools.structured import structured_system_prompt
from m03_multimodal.blocks import file_to_block, pdf_block


def build_file_message(path, instruction):
    """Return ONE user message with the file block FIRST, then the text instruction.

    Contract:
        build_file_message("r01_coffee.png", "Extract the expense.") ->
            {"role": "user", "content": [<image block>, {"type": "text", "text": "Extract the expense."}]}

    Exam point: put images and documents BEFORE the question. Models do
    better when they've "seen" the material before reading what to do with it.
    """
    raise NotImplementedError("TODO m03: build_file_message")


def extract_from_file(client, path):
    """Return (expense_dict, problems) for an image, PDF or text receipt.

    Contract:
        extract_from_file(client, "fixtures/receipts_files/r02_taxi_eur.jpg")
            -> ({"merchant": "Taxi Parisien", "total": 56.0, "currency": "EUR", ...}, [])

    How I'd approach it:
        - messages = [build_file_message(path, "Extract the expense from this receipt.")]
        - client.messages.create(model=..., max_tokens=..., system=structured_system_prompt(),
              messages=messages,
              output_config={"format": {"type": "json_schema", "schema": expense_input_schema()}})
        - log_response(...), json.loads(get_text(response)), validate_expense(...)
        - Log `response.usage.input_tokens`: compare an image's token cost
          with the same receipt as text in m01.
    """
    raise NotImplementedError("TODO m03: extract_from_file")


def collect_citations(response):
    """Return a list of plain dicts describing every citation in the response.

    Contract:
        -> [{"cited_text": "Room rate 245.00 GBP", "document": "Hotel folio",
             "location": "pages 1-2"}, ...]
        For char_location citations use "location": "chars 120-180".
        No citations -> [].

    How I'd approach it:
        for block in response.content:
            if block.type != "text": continue
            for cite in (getattr(block, "citations", None) or []):
                if cite.type == "page_location": location = f"pages {cite.start_page_number}-{cite.end_page_number}"
                elif cite.type == "char_location": ...
                else: location = cite.type
                results.append({...})
    (`or []` handles citations=None, so the for loop doesn't crash.)
    """
    raise NotImplementedError("TODO m03: collect_citations")


def ask_with_citations(client, pdf_path, question):
    """Ask a question about a PDF and return (answer_text, citations_list).

    Contract:
        ask_with_citations(client, ".../r05_hotel_folio.pdf",
                           "What charges on this folio are personal, not business?")
            -> ("The minibar charge of 18.50 GBP ...", [{"cited_text": "Minibar 18.50 GBP", ...}])

    How I'd approach it:
        - content = [pdf_block(pdf_path, title="Hotel folio", citations=True),
                     {"type": "text", "text": question}]
        - No system prompt needed. Use no output_config (see the note above).
        - return get_text(response), collect_citations(response)
    """
    raise NotImplementedError("TODO m03: ask_with_citations")
