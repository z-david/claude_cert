"""m02 part 2: TOOL HANDLERS (your Python that runs when the model asks).

The model only ASKS for a tool call (a `tool_use` block). Your code runs it
and sends the answer back as a `tool_result` block. These functions are that
code. m06 (agent) and m07 (memory) reuse dispatch() and run_tool_calls().

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   A dict that maps names to functions:
#       HANDLERS = {"lookup_policy": lookup_policy, ...}
#       func = HANDLERS.get(name)     -> the function, or None
#       result = func(tool_input)     -> call it like any function
#   try / except ValueError as err:   turn failures into error results.
#   str(err)                          the message inside an exception.
#   json.dumps({...})                 tool results are TEXT; dumps a dict to send data.
#   text.split("\n## ")               split the policy into sections.
#   round(x, 2)                       money to 2 decimals.
#
# API SHAPE
#
#   A tool_use block in response.content (an SDK object, use dots):
#       block.type == "tool_use", block.id == "toolu_01...",
#       block.name == "lookup_policy", block.input == {"topic": "alcohol"}
#
#   The tool_result YOU send back (a plain dict) inside a USER message:
#       {"type": "tool_result",
#        "tool_use_id": "toolu_01...",      # MUST equal block.id
#        "content": "text the model reads",
#        "is_error": True}                  # only when it failed
# ---------------------------------------------------------------------------
"""
import json

from config import DATA_DIR, POLICY_FILE, log
from m00_python.helpers import ask_text, ask_yes_no, read_json, write_json
from m01_prompt.extract import validate_expense

EXPENSES_FILE = DATA_DIR / "expenses.json"

# Fixed practice rates: how many USD one unit of each currency is worth.
RATES_TO_USD = {"USD": 1.0, "EUR": 1.08, "GBP": 1.27, "CAD": 0.73, "JPY": 0.0067}


def record_expense(tool_input):
    """Save one expense after the HUMAN approves. Returns the result text.

    Contract:
        tool_input = the expense dict (from the model's tool_use.input)
        invalid (validate_expense finds problems) -> raise ValueError("; ".join(problems))
        user answers "n"                          -> return "The user declined to record this expense."
        user answers "y"                          -> append to data/expenses.json
                                                     return "Recorded expense #<n>: <merchant> <total> <currency>"

    Why approval lives HERE, in your code: the model asked, but a person
    decides. A declined call is NOT an error. It's a normal answer the model
    should respect (and maybe ask why).

    How I'd approach it:
        - `problems = validate_expense(tool_input)`, then
          `if problems: raise ValueError(...)`
        - Print the expense so the human can see it, then
          `ask_yes_no("Record this expense?")`
        - `expenses = read_json(EXPENSES_FILE, default=[])`, then
          `expenses.append(tool_input)`, then
          `write_json(EXPENSES_FILE, expenses)`
        - `log.info("recorded %s", tool_input["merchant"])`
    """
    raise NotImplementedError("TODO m02: record_expense")


def lookup_policy(tool_input):
    """Return the policy sections that mention the topic.

    Contract:
        {"topic": "alcohol"}  -> the full text of "## 4. Meals" (it mentions alcohol)
        {"topic": "parking"}  -> sections 6 and 10 (both mention parking)
        {"topic": "yacht"}    -> "No policy section matches 'yacht'. Try a broader topic."
                                 (not an error: a useful answer)

    How I'd approach it:
        - `text = POLICY_FILE.read_text(encoding="utf-8")`
        - `sections = text.split("\\n## ")`. Each piece is one section.
        - Match if ANY word of the topic appears in the section (lowercase both):
              words = tool_input["topic"].lower().split()
              for section in sections:
                  for word in words:
                      if word in section.lower(): ...
        - Join the matches with "\\n\\n## ". Put the "## " back so the
          headings look right.
    """
    raise NotImplementedError("TODO m02: lookup_policy")


def convert_currency(tool_input):
    """Convert using RATES_TO_USD. Returns a JSON string.

    Contract:
        {"amount": 56, "from_currency": "EUR", "to_currency": "USD"}
            -> '{"amount": 56, "from": "EUR", "to": "USD", "converted": 60.48}'
        {"from_currency": "XYZ", ...} -> raise ValueError("unsupported currency: XYZ")

    How I'd approach it:
        - `usd = amount * RATES_TO_USD[from]`, then `result = usd / RATES_TO_USD[to]`
        - Check `if code not in RATES_TO_USD:` before using the dict, so you
          raise a clear ValueError and not a KeyError.
        - `return json.dumps({...})`
    """
    raise NotImplementedError("TODO m02: convert_currency")


def ask_user(tool_input):
    """Show the model's question to the human and return their answer.

    Contract:
        {"question": "Who attended the dinner?"}
            prints "Claude asks: Who attended the dinner?"
            human types "Sam, Priya"  -> returns "Sam, Priya"
            human quits (None)        -> returns "The user did not answer."

    How I'd approach it: print, then `ask_text("> ")` from m00, then an `if`.
    """
    raise NotImplementedError("TODO m02: ask_user")


# Fill this in once the four functions above exist:
# map each TOOL NAME (as in schemas.py) to its function. Remember: no ().
HANDLERS = {
    # "record_expense": record_expense,
}


def dispatch(name, tool_input):
    """Run the named tool. Return (content_text, is_error). Never raises.

    Contract:
        dispatch("convert_currency", {...good...}) -> ('{"amount": ...}', False)
        dispatch("convert_currency", {...XYZ...})  -> ("Error: unsupported currency: XYZ", True)
        dispatch("launch_rocket", {})              -> ("Error: unknown tool 'launch_rocket'", True)

    Why "never raises": a failing tool must still produce a tool_result.
    If you skip it, the next API call fails with a 400, because every
    tool_use needs a matching tool_result.

    How I'd approach it:
        - `func = HANDLERS.get(name)`. If it's None, return the unknown-tool error.
        - `try: return func(tool_input), False`
        - `except (ValueError, KeyError, TypeError) as err:` then
          `log.warning(...)` and `return f"Error: {err}", True`
        - Log every call: `log.info("tool %s(%s)", name, tool_input)`
    """
    raise NotImplementedError("TODO m02: dispatch")


def make_tool_result(tool_use_id, content, is_error=False):
    """Build one tool_result dict.

    Contract:
        make_tool_result("toolu_1", "ok")        -> {"type": "tool_result", "tool_use_id": "toolu_1", "content": "ok"}
        make_tool_result("toolu_1", "bad", True) -> same plus "is_error": True
    (Only add the is_error key when it's True. That keeps the request clean.)
    """
    raise NotImplementedError("TODO m02: make_tool_result")


def run_tool_calls(response, dispatch_func=None):
    """Run EVERY tool_use block in a response. Return the list of tool_result dicts.

    Contract:
        response.content == [thinking, text, tool_use(id=A), tool_use(id=B)]
            -> [tool_result(A), tool_result(B)]   (same order, ids matched)
        no tool_use blocks -> []

    The caller then sends ALL of them in ONE user message:
        {"role": "user", "content": run_tool_calls(response)}
    Sending one message per result works, but it teaches the model to stop
    making parallel calls. That's an exam point.

    `dispatch_func` lets m07 plug in a dispatcher that also knows the memory
    tool. If it's None, use this module's dispatch.

    How I'd approach it:
        - `if dispatch_func is None: dispatch_func = dispatch`
        - loop blocks; `if block.type == "tool_use":`
              `content, is_error = dispatch_func(block.name, block.input)`
              `results.append(make_tool_result(block.id, content, is_error))`
    """
    raise NotImplementedError("TODO m02: run_tool_calls")
