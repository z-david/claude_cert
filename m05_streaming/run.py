"""Runner for m05. This file is complete.

    python -m m05_streaming.run chat     # streamed chat, one question at a time
    python -m m05_streaming.run events   # prints EVERY raw event (uses describe_event)
    python -m m05_streaming.run tools    # watch tool input arrive as input_json_delta
"""
import sys

from config import MODEL, get_client
from m00_python.helpers import ask_text
from m02_tools.schemas import all_tools
from m05_streaming.stream import describe_event, stream_reply


def show_stats(stats):
    print(f"\n\n[first text after {stats['first_text_seconds']}s, total {stats['total_seconds']}s, "
          f"{stats['events']} events, stop_reason={stats['stop_reason_from_delta']}]")


def chat(client):
    while True:
        question = ask_text("\nYou (blank line + Ctrl+Z to quit): ")
        if question is None:
            return
        final, stats = stream_reply(client, [{"role": "user", "content": question}])
        show_stats(stats)


def events(client):
    question = ask_text("Prompt: ") or "Say hello in five words."
    with client.messages.stream(model=MODEL, max_tokens=2000,
                                messages=[{"role": "user", "content": question}]) as stream:
        for event in stream:
            line = describe_event(event)
            if line is not None:
                print(line)


def tools(client):
    question = "What is the hotel nightly limit in London, and what is 245 GBP in USD?"
    print("Q:", question, "\n(set DESK_LOG_LEVEL=DEBUG to see every input_json_delta)\n")
    final, stats = stream_reply(client, [{"role": "user", "content": question}], tools=all_tools())
    for block in final.content:
        if block.type == "tool_use":
            print(f"\nfinal tool_use: {block.name}({block.input})")
    show_stats(stats)


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "chat"
    client = get_client()
    if command == "chat":
        chat(client)
    elif command == "events":
        events(client)
    elif command == "tools":
        tools(client)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
