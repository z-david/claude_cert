"""Interactive runner for m01. This file is complete.

    python -m m01_prompt.run

Pick a fixture receipt (or type a one-line receipt) and see what YOUR prompt
extracts. Loop until you choose "quit".
"""
from config import RECEIPTS_TEXT, get_client, log
from m00_python.helpers import ask_choice, ask_text
from m01_prompt.extract import extract_expense


def main():
    client = get_client()
    receipt_files = sorted(RECEIPTS_TEXT.glob("*.txt"))
    names = [p.name for p in receipt_files] + ["type my own", "quit"]

    while True:
        choice = ask_choice("Which receipt?", names)
        if choice is None or choice == "quit":
            print("Bye.")
            return
        if choice == "type my own":
            receipt_text = ask_text("Receipt text (one line): ")
            if receipt_text is None:
                continue
        else:
            receipt_text = (RECEIPTS_TEXT / choice).read_text(encoding="utf-8")

        try:
            expense, problems = extract_expense(client, receipt_text)
        except ValueError as err:
            log.error("could not parse the model's answer: %s", err)
            continue

        print("\nExtracted:")
        for key, value in expense.items():
            print(f"  {key:9} {value!r}")
        print("Problems:", problems or "none")
        print()


if __name__ == "__main__":
    main()
