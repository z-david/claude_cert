"""Runner for m08. This file is complete.

    python -m m08_context.run lint      # check prompts for cache breakers (free)
    python -m m08_context.run tokens    # long context vs RAG token counts (count_tokens, free)
    python -m m08_context.run cache     # ask 3 questions; watch cache reads appear
"""
import sys

from config import POLICY_FILE, get_client
from m08_context.context import (
    BASE_PROMPT, ask_long_context, build_cached_system, compare_token_costs,
    count_breakpoints, find_cache_breakers, load_policy_index,
)

QUESTIONS = [
    "Can I claim the minibar at my hotel?",
    "Is a 78 USD bottle of wine at a client dinner reimbursable?",
    "How much can I claim for 3 days of airport parking?",
]


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "lint"
    policy_text = POLICY_FILE.read_text(encoding="utf-8")

    if command == "lint":
        bad_prompt = f"{BASE_PROMPT}\nCurrent time: 2026-12-10 08:14"
        print("BASE_PROMPT  :", find_cache_breakers(BASE_PROMPT) or "clean")
        print("bad prompt   :", find_cache_breakers(bad_prompt))
        print("policy text  :", find_cache_breakers(policy_text) or "clean")
        system = build_cached_system(BASE_PROMPT, policy_text)
        print("breakpoints  :", count_breakpoints(system, [], [{"role": "user", "content": "hi"}]))
        return

    client = get_client()
    if command == "tokens":
        index = load_policy_index(policy_text)
        for question in QUESTIONS:
            print(question, "->", compare_token_costs(client, question, policy_text, index))
    elif command == "cache":
        for number, question in enumerate(QUESTIONS, start=1):
            answer, report = ask_long_context(client, question, policy_text)
            print(f"\nQ{number}: {question}\n{answer}\n  usage: {report}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
