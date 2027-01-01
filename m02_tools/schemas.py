"""m02 part 1: TOOL DEFINITIONS (schemas). YOU WRITE THESE.

A tool definition is just a dict. The model never sees your Python function;
it only sees the name, the description and the input_schema. So the schema
and the descriptions ARE the prompt for tool use. Write them as carefully as
the m01 system prompt.

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   Nested dict/list literals.    {"type": "object", "properties": {...}}
#   Returning a dict from a function, so every caller gets a fresh copy
#   (a module-level dict could be changed by one caller and break another).
#   dict(tool) / {**tool, "strict": True}   copy a dict and add/override a key.
#   re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", name)   check a string's pattern.
#   sorted(a) == sorted(b)        compare two lists ignoring order.
#
# API SHAPE: one tool definition
#
#   {
#     "name": "get_weather",                       # [a-zA-Z0-9_-]{1,64}
#     "description": "What it does, WHEN to use it, what it returns, limits.",
#     "strict": True,                              # optional: guarantees input matches schema
#     "input_schema": {                            # JSON Schema, always type "object"
#       "type": "object",
#       "properties": {
#         "city":  {"type": "string", "description": "City name, e.g. 'Paris'"},
#         "units": {"type": "string", "enum": ["c", "f"]},
#         "day":   {"type": ["string", "null"], "description": "YYYY-MM-DD or null for today"}
#       },
#       "required": ["city", "units", "day"],      # strict mode: list EVERY property
#       "additionalProperties": False              # strict mode: required
#     }
#   }
# ---------------------------------------------------------------------------
"""
import re

from m01_prompt.extract import CATEGORIES
# *what*, *when to use it*, *what it returns*, *its limits*

def expense_input_schema():
    """Return the JSON Schema for ONE expense: the README's expense dict.

    m02, m03 and m04 all reuse this one schema. Change it in one place only.

    Contract:
        returns {"type": "object", "properties": {...six fields...},
                 "required": [all six], "additionalProperties": False}
        - merchant: string
        - date:     ["string", "null"], description says YYYY-MM-DD, null if not on the receipt
        - total:    number, description says "amount actually paid, in the receipt's currency"
        - currency: string, description says 3-letter ISO code like USD, EUR
        - category: string with "enum": CATEGORIES
        - notes:    string, description says what belongs there (attendees, alcohol, ...)

    Schema-design ideas (exam topics):
        - `enum` stops the model inventing categories.
        - Descriptions on EACH property are instructions the model reads.
        - Nullable (["string", "null"]) is better than "make it up" for missing data.
    """
    return {
        "type": "object",
        "properties": {
            "merchant": {
                "type": "string",
                "description": "The merchant name, e.g. 'Starbucks', 'Hilton', 'Uber'."
            },
            "date": {
                "type": ["string", "null"],
                "description": "The date of the expense in YYYY-MM-DD format, or null if not on the receipt."
            },
            "total": {
                "type": "number",
                "description": "The total amount actually paid, in the receipt's currency."
            },
            "currency": {
                "type": "string",
                "description": "The 3-letter ISO currency code, e.g. USD, EUR, GBP."
            },
            "category": {
                "type": "string",
                "enum": CATEGORIES,
                "description": f"The expense category, must be one of: {', '.join(CATEGORIES)}."
            },
            "notes": {
                "type": "string",
                "description": (
                    "Additional notes about the expense, such as attendees for a client dinner, "
                    "whether alcohol was included, or any other relevant details."
                )
            }
        },
        "required": ["merchant", "date", "total", "currency", "category", "notes"],
        "additionalProperties": False
    }


def record_expense_tool():
    """Return the `record_expense` tool definition (strict).

    Contract:
        {"name": "record_expense",
         "description": "...",           # say: saves ONE expense; ask the user's approval
                                         # first; call once per receipt
         "strict": True,
         "input_schema": expense_input_schema()}
    """
    return {
        "name": "record_expense",
        "description": (
            "Saves ONE expense to the system. Before calling this tool, ask the user for approval. "
            "Call this tool once per receipt.  Returns a confirmation message with the expense number, or a message saying the user declined."
        ),
        "strict": True,
        "input_schema": expense_input_schema()
    }


def lookup_policy_tool():
    """Return the `lookup_policy` tool: search the expense policy by topic.

    Contract:
        input: {"topic": str}  e.g. "alcohol", "hotel limit", "parking"
        description says: use it BEFORE answering any question about what is
        allowed, and that it returns the matching policy section text.
        Make it strict (required + additionalProperties False).
    """
    return {
        "name": "lookup_policy",
        "description": (
            "Search the expense policy by topic. Use this tool before answering any question about what is allowed. "
            "Returns the matching policy section text."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "The topic to search for in the expense policy, e.g. 'alcohol', 'hotel limit', 'parking'."
                }
            },
            "required": ["topic"],
            "additionalProperties": False
        }
    }


def convert_currency_tool():
    """Return the `convert_currency` tool.

    Contract:
        input: {"amount": number, "from_currency": str, "to_currency": str}
        Description: lists the supported codes (USD EUR GBP CAD JPY) so the
        model knows the limits up front.
        Strict.
    """
    return {
        "name": "convert_currency",
        "description": (
            "Convert an amount from one currency to another. Supported codes: USD, EUR, GBP, CAD, JPY.  "
            "Returns the converted amount as a number."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {
                    "type": "number",
                    "description": "The amount of money to convert."
                },
                "from_currency": {
                    "type": "string",
                    "description": "The 3-letter ISO code of the currency to convert from (e.g., USD, EUR)."
                },
                "to_currency": {
                    "type": "string",
                    "description": "The 3-letter ISO code of the currency to convert to (e.g., USD, EUR)."
                }
            },
            "required": ["amount", "from_currency", "to_currency"],
            "additionalProperties": False
        }
    }


def ask_user_tool():
    """Return the `ask_user` tool: lets the MODEL ask the human a question.

    Contract:
        input: {"question": str}
        Description: use it only when information needed to finish the task
        is missing and cannot be found with the other tools (for example an
        unreadable total, or which attendees were at a client dinner).
        Strict.

    This is human-in-the-loop from the model's side. Approval prompts in
    handlers.py are human-in-the-loop from YOUR code's side. Know both.
    """
    return {
        "name": "ask_user",
        "description": (
            "Ask the user a question when information needed to finish the task is missing and cannot be found with the other tools. "
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "The question to ask the user."
                }
            },
            "required": ["question"],
            "additionalProperties": False
        }
    }


def all_tools():
    """Return a list of all four tool definitions, ALWAYS in the same order.

    Why the order matters: prompt caching (m08) matches the request byte for
    byte, and tools come first. A different order means a cache miss.
    """
    return [
        record_expense_tool(),
        lookup_policy_tool(),
        convert_currency_tool(),
        ask_user_tool()
    ]


def check_tool_definition(tool):
    """Lint a tool definition. Return a list of problem strings ([] = fine).

    Pure function, no API call. This is where you prove you know the rules.

    Contract (each failing rule adds one message):
        name doesn't match [a-zA-Z0-9_-]{1,64}         -> "bad name: ..."
        description missing or under 30 characters     -> "description too short"
        input_schema["type"] != "object"               -> "input_schema must be type object"
        strict is True and additionalProperties is not False
                                                       -> "strict needs additionalProperties: false"
        strict is True and `required` doesn't list every property
                                                       -> "strict needs every property in required"
        any property without a "description" (other than ones with an enum)
                                                       -> "property X has no description"

    How I'd approach it:
        - `problems = []`, then one `if` per rule.
        - `schema = tool.get("input_schema", {})` and
          `props = schema.get("properties", {})`. `.get` with a default
          avoids KeyError.
        - `for prop_name, prop in props.items():` for the description rule.
    """
    problems = []

    # Check name pattern
    name = tool.get("name", "")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", name):
        problems.append(f"bad name: {name}")

    # Check description length
    description = tool.get("description", "")
    if len(description) < 30:
        problems.append("description too short")

    # Check input_schema type
    schema = tool.get("input_schema", {})
    if schema.get("type") != "object":
        problems.append("input_schema must be type object")

    # Check strict rules
    strict = tool.get("strict", False)
    props = schema.get("properties", {})
    required_props = set(schema.get("required", []))
    
    if strict:
        if schema.get("additionalProperties") is not False:
            problems.append("strict needs additionalProperties: false")
        if required_props != set(props.keys()):
            problems.append("strict needs every property in required")

    # Check for property descriptions
    for prop_name, prop in props.items():
        if "description" not in prop and "enum" not in prop:
            problems.append(f"property {prop_name} has no description")

    return problems


