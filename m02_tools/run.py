"""Runner for m02. This file is complete.

    python -m m02_tools.run lint        # check your tool definitions (no API call)
    python -m m02_tools.run compare     # approaches B, C, D on one receipt
    python -m m02_tools.run ask         # ONE round of real tool use with a question

"ask" does exactly one tool round on purpose: call, run the tools, call
again. The loop that keeps going is m06's job.
"""
import sys

from config import MAX_TOKENS, MODEL, RECEIPTS_TEXT, get_client, log_response
from m00_python.helpers import ask_choice, ask_text
from m01_prompt.extract import get_text, validate_expense
from m02_tools.handlers import run_tool_calls
from m02_tools.schemas import all_tools, check_tool_definition
from m02_tools.structured import (
    extract_with_json_output, extract_with_strict_tool, try_forced_tool_choice,
)

ASK_SYSTEM = (
    "You help employees with expenses. Use lookup_policy before answering "
    "policy questions and convert_currency for any currency math."
)


def lint():
    for tool in all_tools():
        problems = check_tool_definition(tool)
        print(f"{tool['name']:18}", "OK" if not problems else problems)


def compare(client):
    names = [p.name for p in sorted(RECEIPTS_TEXT.glob("*.txt"))]
    choice = ask_choice("Which receipt?", names)
    if choice is None:
        return
    text = (RECEIPTS_TEXT / choice).read_text(encoding="utf-8")

    strict = extract_with_strict_tool(client, text)
    print("\nB strict tool  :", strict)
    if strict is not None:
        print("  problems:", validate_expense(strict) or "none")

    data = extract_with_json_output(client, text)
    print("\nC json output  :", data)
    print("  problems:", validate_expense(data) or "none")

    print("\nD forced choice:", try_forced_tool_choice(client, text))


def ask(client):
    question = ask_text("Question (try: 'I paid 56 EUR for a taxi and 40 USD for wine at a "
                        "client dinner. What can I claim in USD?'): ")
    if question is None:
        return
    messages = [{"role": "user", "content": question}]
    tools = all_tools()

    first = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS, system=ASK_SYSTEM,
                                   tools=tools, messages=messages)
    log_response(first, "round 1")
    if first.stop_reason != "tool_use":
        print(get_text(first))
        return

    results = run_tool_calls(first)
    print(f"\n[ran {len(results)} tool call(s) in one round]")
    messages.append({"role": "assistant", "content": first.content})
    messages.append({"role": "user", "content": results})

    second = client.messages.create(model=MODEL, max_tokens=MAX_TOKENS, system=ASK_SYSTEM,
                                    tools=tools, messages=messages)
    log_response(second, "round 2")
    print("\n" + get_text(second))
    if second.stop_reason == "tool_use":
        print("\n(The model wanted another tool round. m06 will handle that with a loop.)")


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "lint"
    if command == "lint":
        lint()
    elif command == "compare":
        compare(get_client())
    elif command == "ask":
        ask(get_client())
    else:
        print("usage: python -m m02_tools.run [lint|compare|ask]")


if __name__ == "__main__":
    main()
