"""Receipt-text extraction (prompt craft)."""
import json

from config import MAX_TOKENS, MODEL, log, log_response

SYSTEM = """You extract expense data from receipts for a finance system that parses
your answer automatically, so the format matters.

Return ONE JSON object with exactly these keys:
  merchant (string), date ("YYYY-MM-DD" or null if not printed),
  total (number: the amount actually paid), currency (3-letter code, as printed),
  category (one of: meals, lodging, ground_transport, airfare, office_supplies, other),
  notes (string: anything a reviewer should know, e.g. alcohol, attendees).
Never guess a date. Never convert currency."""


def build_messages(receipt_text):
    return [
        {"role": "user", "content": f"<receipt>\n{receipt_text}\n</receipt>"},
        {"role": "assistant", "content": "{"},
    ]


def extract_text_receipt(client, receipt_text):
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM,
        messages=build_messages(receipt_text),
    )
    log_response(response, "extract_text")
    text = response.content[0].text
    log.debug("raw model text: %r", text)
    return json.loads("{" + text)
