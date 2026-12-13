"""Broken Desk: the whole Expense Desk in one app, with planted bugs.

    python -m m09_debug.broken_desk.main extract <file>     text, image or PDF receipt
    python -m m09_debug.broken_desk.main chat               the agent (tools, streaming, memory)
    python -m m09_debug.broken_desk.main cache              two policy questions; cache numbers
    python -m m09_debug.broken_desk.main memory-selftest    hostile paths vs the memory backend (free)
    python -m m09_debug.broken_desk.main batch-submit       all receipts as one batch (costs money)
    python -m m09_debug.broken_desk.main batch-wait
    python -m m09_debug.broken_desk.main batch-results
"""
import json
import sys
from pathlib import Path

from config import MAX_TOKENS, MODEL, RECEIPTS_FILES, RECEIPTS_TEXT, get_client, log
from m09_debug.broken_desk import agent, batch, context, memory, prompts, tools
from m09_debug.broken_desk.files import file_blocks


def all_receipts():
    return sorted(RECEIPTS_TEXT.glob("*.txt")) + sorted(RECEIPTS_FILES.iterdir())


def cmd_extract(client, path):
    path = Path(path)
    if path.suffix == ".txt":
        print("prompt-only :", prompts.extract_text_receipt(client, path.read_text(encoding="utf-8")))
    print("tool schema :", tools.extract_with_tool(client, file_blocks(path)))


def cmd_chat(client):
    history = []
    print("Ask about expenses. Ctrl+C to quit.")
    while True:
        try:
            text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if text:
            print("Agent: ", end="")
            agent.run(client, history, text)


def cmd_cache(client):
    for question in ["Is the minibar reimbursable?", "What is the London hotel limit?"]:
        response = client.messages.create(
            model=MODEL, max_tokens=MAX_TOKENS, system=context.build_system(),
            messages=[{"role": "user", "content": question}],
        )
        print(question, "->", context.cache_numbers(response))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    command = sys.argv[1]

    if command == "memory-selftest":
        memory.selftest()
        return

    client = get_client()
    if command == "extract" and len(sys.argv) > 2:
        cmd_extract(client, sys.argv[2])
    elif command == "chat":
        cmd_chat(client)
    elif command == "cache":
        cmd_cache(client)
    elif command == "batch-submit":
        batch.submit(client, all_receipts())
    elif command == "batch-wait":
        state = json.loads(batch.STATE_FILE.read_text(encoding="utf-8"))
        batch.wait(client, state["batch_id"])
    elif command == "batch-results":
        for row in batch.collect(client):
            print(row)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
