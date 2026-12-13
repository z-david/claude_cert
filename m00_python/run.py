"""Demo for m00. This file is complete. It calls YOUR helpers.

Run from the claude_cert folder:
    python -m m00_python.run
"""
from config import DATA_DIR, log
from m00_python.helpers import (
    ask_choice, ask_text, ask_yes_no, parse_amount, read_json, write_json,
)


def main():
    log.info("m00 demo starting")

    name = ask_text("Your name: ")
    if name is None:
        print("Bye.")
        return
    print(f"Hello, {name}.")

    likes_python = ask_yes_no("Do you like Python so far?")
    print("likes_python =", likes_python)

    category = ask_choice(
        "Pick a category:",
        ["meals", "lodging", "ground_transport", "airfare", "office_supplies", "other"],
    )
    print("category =", category)

    demo_path = DATA_DIR / "m00_demo.json"
    write_json(demo_path, {"name": name, "likes_python": likes_python, "category": category})
    print("read back:", read_json(demo_path))
    print("missing file ->", read_json(DATA_DIR / "nope.json", default=[]))

    for sample in ["12.50", "$1,234.00", " 56,00 ", "abc", 42]:
        print(f"parse_amount({sample!r}) -> {parse_amount(sample)!r}")


if __name__ == "__main__":
    main()
