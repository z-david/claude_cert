"""m02 part 3: three ways to get STRUCTURED data back, and when each works.

  A. Prompt + parse (you did this in m01): works everywhere, but can fail.
  B. Strict tool: the model calls record_expense, and its input is guaranteed
     to match your schema. But with tool_choice "auto" it MIGHT NOT CALL IT.
  C. Structured outputs (output_config.format): the reply text IS valid JSON
     for your schema. Use it when you only want data back, not an action.

And one that DOESN'T work on this model, which you'll prove on purpose:
  D. Forcing a tool with tool_choice {"type": "tool", "name": ...} gives a 400 on MODEL.

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   import anthropic; except anthropic.BadRequestError as err:   catch a 400.
#   err.message                         the API's explanation text.
#   next((b for b in items if cond), None)
#       "first item that matches, or None". Same as a for loop with an
#       early return; write the loop if that's clearer for you.
#
# API SHAPES
#
#   B.  client.messages.create(..., tools=[record_expense_tool()],
#                              tool_choice={"type": "auto"})      # the default
#       then find the block with block.type == "tool_use"; block.input is a dict.
#
#   C.  client.messages.create(..., output_config={"format": {
#            "type": "json_schema", "schema": expense_input_schema()}})
#       then json.loads(<the text block's text>)
#
#   D.  tool_choice={"type": "tool", "name": "record_expense"}   -> 400 on MODEL
#       tool_choice={"type": "any"}                              -> 400 on MODEL
#       tool_choice={"type": "none"}                             -> allowed: no tools this turn
# ---------------------------------------------------------------------------
"""
import json

import anthropic

from config import MAX_TOKENS, MODEL, log, log_response
from m01_prompt.extract import get_text, validate_expense
from m02_tools.schemas import expense_input_schema, record_expense_tool


def structured_system_prompt():
    """Return a SHORT system prompt for B and C.

    It's shorter than m01's because the schema now carries the format rules.
    Keep the judgment rules (don't guess dates, keep original currency,
    total = amount paid). Drop the "<expense> tags" instructions: they would
    conflict with B and C.
    """
    raise NotImplementedError("TODO m02: structured_system_prompt")


def extract_with_strict_tool(client, receipt_text):
    """Approach B. Return the expense dict from the record_expense call, or None.

    Contract:
        model calls record_expense -> return block.input (a dict that already matches the schema)
        model replies with text only -> log.warning(...) and return None

    How I'd approach it:
        - The user turn should say plainly: "Call the record_expense tool with
          the data from this receipt." With tool_choice auto, the prompt is
          what steers the model to the tool.
        - `log_response(response, "strict_tool")`
        - Loop the blocks; return `block.input` for the first
          `block.type == "tool_use" and block.name == "record_expense"`.
    Note: this function does NOT run record_expense (no approval prompt). It
    only reads what the model wanted to send.
    """
    raise NotImplementedError("TODO m02: extract_with_strict_tool")


def extract_with_json_output(client, receipt_text):
    """Approach C. Return the expense dict parsed from structured output.

    Contract:
        returns a dict; validate_expense(result) should be []

    How I'd approach it:
        - Pass output_config as in the API SHAPE above.
        - `text = get_text(response)` (from m01), then `return json.loads(text)`.
    """
    raise NotImplementedError("TODO m02: extract_with_json_output")


def try_forced_tool_choice(client, receipt_text):
    """Approach D. Show that forcing a tool fails on MODEL. Return the error message str.

    Contract:
        returns something like "tool_choice: type "tool" and "any" are not supported for this model."
        (If it ever succeeds, for example after you change MODEL to an older
        one, return "forced tool_choice worked on <model>".)

    How I'd approach it:
        try:
            client.messages.create(..., tool_choice={"type": "tool", "name": "record_expense"})
            return f"forced tool_choice worked on {MODEL}"
        except anthropic.BadRequestError as err:
            log.info("expected 400: %s", err.message)
            return err.message
    """
    raise NotImplementedError("TODO m02: try_forced_tool_choice")
