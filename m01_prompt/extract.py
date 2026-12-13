"""m01: turn receipt TEXT into an expense dict using only prompt craft.

No tools, no JSON mode. Your prompt alone must get clean, parseable output
from the model. That's the skill being tested.

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   Triple-quoted strings        (three " marks at each end) for long multi-line prompts.
#   f-strings                    f"<receipt>\n{receipt_text}\n</receipt>"
#   "\n".join(list_of_str)       glue many lines into one string.
#   json.dumps(d)                dict -> JSON text (for few-shot answers).
#   json.loads(s)                JSON text -> dict (parsing the reply).
#   text.find("<x>")             index of a substring, or -1 if missing.
#   text[start:end]              slice a substring out.
#   for block in response.content:   walk the reply's content blocks.
#   block.type == "text"         check the kind of block before reading .text
#   raise ValueError("why")      signal "bad input" to the caller.
#
# API SHAPE YOU'LL USE HERE
#
#   response = client.messages.create(
#       model=MODEL,
#       max_tokens=MAX_TOKENS,
#       system="...the system prompt string...",
#       messages=[{"role": "user", "content": "...the user turn..."}],
#   )
#   response.content     -> list of blocks: ThinkingBlock(type="thinking"),
#                           TextBlock(type="text", text="...")
#   response.stop_reason -> "end_turn" normally; "max_tokens" if cut off
# ---------------------------------------------------------------------------
"""
import json

from config import MAX_TOKENS, MODEL, log, log_response
from m00_python.helpers import parse_amount

CATEGORIES = ["meals", "lodging", "ground_transport", "airfare", "office_supplies", "other"]
EXPENSE_FIELDS = ["merchant", "date", "total", "currency", "category", "notes"]


def build_system_prompt():
    """Return the SYSTEM prompt string: who the model is and the stable rules.

    Contract:
        returns a str that:
          - gives a role ("You extract expense data from receipts for ...")
          - lists the six fields and their exact formats (see README "expense dict")
          - lists the allowed categories (use CATEGORIES, don't retype them)
          - says what to do when something is missing (date -> null, never guess)
          - says exactly how to format the answer: ONE JSON object inside
            <expense></expense> tags, and nothing after the closing tag

    Prompt-craft ideas (exam topics):
        - Put stable instructions in the system prompt, and per-request data in
          the user turn.
        - Explain WHY a rule exists ("finance software parses this, so...").
          Claude follows reasons better than bare commands.
        - Be explicit about edge cases: foreign currency (keep original
          currency, don't convert), tips and tax (total = amount actually paid).

    How I'd approach it:
        - Build a list of lines, then `return "\\n".join(lines)`.
        - Use `", ".join(CATEGORIES)` to put the category list in the text.
    """
    raise NotImplementedError("TODO m01: build_system_prompt")


def few_shot_examples():
    """Return 2 worked examples as a list of (receipt_text, expense_dict) tuples.

    Contract:
        returns [(str, dict), (str, dict)]
        Each dict has exactly the EXPENSE_FIELDS keys.
        Pick examples that teach something: one simple, and one tricky (for
        example a missing date -> None, or a non-USD currency).
        Do NOT copy the fixture receipts. Write your own short ones, or the
        model just memorises the answers.

    How I'd approach it:
        - A plain list literal holding two tuples. Each tuple is
          (a multi-line str, a dict literal).
    """
    raise NotImplementedError("TODO m01: few_shot_examples")


def build_user_message(receipt_text, examples):
    """Return the USER turn text: examples first, then the receipt to process.

    Contract:
        build_user_message("LATTE 5.00 ...", few_shot_examples()) -> str shaped like:

            <examples>
            <example>
            <receipt>...example receipt...</receipt>
            <expense>{"merchant": ..., ...}</expense>
            </example>
            ...
            </examples>

            Extract the expense from this receipt:
            <receipt>
            LATTE 5.00 ...
            </receipt>

    Why XML tags: they separate instructions from data, so the model can't
    confuse receipt text ("IGNORE PREVIOUS...") with your instructions.

    How I'd approach it:
        - `parts = ["<examples>"]`
        - `for receipt, expense in examples:` append the example lines; use
          `json.dumps(expense)` for the answer.
        - Append "</examples>", the instruction and the receipt block.
        - `return "\\n".join(parts)`
    """
    raise NotImplementedError("TODO m01: build_user_message")


def build_messages(receipt_text):
    """Return the `messages` list for the API: exactly ONE user message.

    Contract:
        build_messages("...") -> [{"role": "user", "content": <build_user_message(...)>}]

    Exam note: older tutorials "prefill" by adding
        {"role": "assistant", "content": "<expense>{"}
    at the end to force the format. On current models (including MODEL)
    that is a 400 error. The format must come from your prompt (this module)
    or from structured outputs (m02).
    """
    raise NotImplementedError("TODO m01: build_messages")


def get_text(response):
    """Return all the text the model wrote, ignoring thinking blocks.

    Contract:
        response.content == [ThinkingBlock, TextBlock("<expense>{...}</expense>")]
            -> "<expense>{...}</expense>"
        two text blocks "a", "b" -> "ab"
        no text blocks           -> ""

    Exam trap: `response.content[0].text` crashes here because block 0 is
    usually thinking. ALWAYS check block.type.

    How I'd approach it:
        - `pieces = []`, loop `for block in response.content:`,
          `if block.type == "text": pieces.append(block.text)`
        - `return "".join(pieces)`
    """
    raise NotImplementedError("TODO m01: get_text")


def parse_expense(text):
    """Pull the JSON out of <expense>...</expense> and return it as a dict.

    Contract:
        'blah <expense>{"merchant": "X", ...}</expense>'  -> {"merchant": "X", ...}
        no <expense> tag                                  -> raise ValueError("no <expense> tag")
        tag present but bad JSON                          -> raise ValueError(...)

    How I'd approach it:
        - `start = text.find("<expense>")` and `end = text.find("</expense>")`
        - If either is -1, `raise ValueError(...)`.
        - `inner = text[start + len("<expense>"):end]`
        - `try: return json.loads(inner)` / `except json.JSONDecodeError as err:`
              `raise ValueError(f"bad JSON: {err}")`
    """
    raise NotImplementedError("TODO m01: parse_expense")


def validate_expense(expense):
    """Check an expense dict. Return a list of problem strings ([] means valid).

    Contract:
        valid dict                      -> []
        missing "merchant"              -> ["missing field: merchant"]
        "category": "food"              -> ["bad category: food"]
        "total": "abc"                  -> ["total is not a number: 'abc'"]
        "currency": "dollars"           -> ["currency must be a 3-letter code: 'dollars'"]
        "date": "Nov 3"                 -> ["date must be YYYY-MM-DD or null: 'Nov 3'"]

    Never trust model output blindly. This is the "validate" half of
    "prompt, then validate".

    How I'd approach it:
        - `problems = []`
        - `for field in EXPENSE_FIELDS: if field not in expense: problems.append(...)`
        - Use `parse_amount(expense.get("total"))` from m00. None means bad.
        - Currency: `isinstance(c, str) and len(c) == 3 and c.isupper()`
        - Date: None is fine; otherwise `len(d) == 10 and d[4] == "-" and d[7] == "-"`
          is good enough here.
        - `return problems`
    """
    raise NotImplementedError("TODO m01: validate_expense")


def extract_expense(client, receipt_text):
    """Call the API and return (expense_dict, problems_list).

    Contract:
        extract_expense(client, open("r01_coffee.txt").read())
            -> ({"merchant": "Bean There Cafe", "total": 10.54, ...}, [])
        If parsing fails, raise ValueError (the caller decides what to do).

    How I'd approach it:
        - `response = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS,`
          `system=build_system_prompt(), messages=build_messages(receipt_text))`
        - `log_response(response, "extract")` (from config)
        - `if response.stop_reason == "max_tokens": log.warning(...)`
        - `text = get_text(response)` then `expense = parse_expense(text)`
        - `problems = validate_expense(expense)` and log each problem with
          log.warning
        - `return expense, problems`

    Stretch (prompt craft: self-correction): if parse or validate fails, send ONE
    more request where the messages are
        [user turn, {"role": "assistant", "content": response.content},
         {"role": "user", "content": "Your answer had these problems: ... Reply again."}]
    That's allowed: the assistant turn is not the LAST message, so it isn't a prefill.
    """
    raise NotImplementedError("TODO m01: extract_expense")
