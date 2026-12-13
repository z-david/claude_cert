"""Chat with the memory agent. This file is complete.

    python -m m07_memory.run

Commands:  /new (start a NEW session: empty history, same memory files)
           /memories (show the files on disk)   /quit
"""
from config import MEMORY_DIR, get_client
from m00_python.helpers import ask_text
from m07_memory.memory_store import build_memory_agent

SCRIPT = """Try this:
  1. "My home currency is CAD and I'm in the Platform team, cost center PT-42."
  2. /new
  3. "What's my cost center, and what is 75 USD in my home currency?"
     (a brand-new session: the answer can only come from memory)
"""


def show_memory_files():
    if not MEMORY_DIR.exists():
        print("  (no memories yet)")
        return
    for path in sorted(MEMORY_DIR.rglob("*")):
        if path.is_file():
            print(f"  --- {path.relative_to(MEMORY_DIR)} ---")
            print("  " + path.read_text(encoding="utf-8").replace("\n", "\n  "))


def main():
    client = get_client()
    agent = build_memory_agent(client)
    print(SCRIPT)
    while True:
        text = ask_text("\nYou: ")
        if text is None or text == "/quit":
            return
        if text == "/new":
            agent = build_memory_agent(client)
            print("(new session: the conversation history is empty)")
            continue
        if text == "/memories":
            show_memory_files()
            continue
        print("Agent: ", end="")
        agent.run(text)


if __name__ == "__main__":
    main()
