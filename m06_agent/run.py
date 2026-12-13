"""Chat with your agent. This file is complete.

    python -m m06_agent.run

Commands inside the chat:  /history   /reset   /quit
"""
from config import get_client
from m00_python.helpers import ask_text
from m06_agent.agent import Agent

TRY_THESE = """Try:
  - What's the hotel limit in London, and was 245 GBP a night OK?
  - I had a client dinner for 317.19 USD with a 78 USD bottle of wine. What can I claim?
  - Record my parking at SFO: 75 USD on 2026-11-27.
  - Record my lunch.            (it should ASK you for the missing details)
"""


def main():
    agent = Agent(get_client())
    print(TRY_THESE)
    while True:
        text = ask_text("\nYou: ")
        if text is None or text == "/quit":
            print("Bye.")
            return
        if text == "/reset":
            agent.reset()
            print("(history cleared)")
            continue
        if text == "/history":
            for line in agent.history_summary():
                print("  " + line)
            continue
        print("Agent: ", end="")
        try:
            answer = agent.run(text)
        except KeyboardInterrupt:
            print("\n(interrupted)")
            continue
        # The text was already streamed. Print the return value only if it
        # adds something (a guardrail message).
        if answer.startswith("Stopped") or answer.startswith("The request was declined"):
            print("\n" + answer)


if __name__ == "__main__":
    main()
