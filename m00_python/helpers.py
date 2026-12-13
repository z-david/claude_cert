"""m00 helpers: small, reusable Python functions. YOU WRITE THESE.

Later modules import them:
    from m00_python.helpers import ask_text, ask_yes_no, ask_choice
    from m00_python.helpers import read_json, write_json, parse_amount

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   input("prompt> ")          waits for the user, returns a str (never None).
#                              Pressing Enter on its own returns "".
#   text.strip()               removes spaces/newlines at both ends.
#   text.lower()               "YES" -> "yes"
#   while True: ... return x   loop until you have a good answer; `return`
#                              leaves the function, which ends the loop too.
#   try: ... except EOFError:  Ctrl+Z+Enter (Windows) / Ctrl+D (Mac/Linux)
#                              makes input() raise EOFError.
#                              Ctrl+C raises KeyboardInterrupt.
#   with open(path, "r", encoding="utf-8") as f:   opens and auto-closes.
#   json.load(f) / json.dump(data, f, indent=2)    file <-> Python objects.
#   Path(path).parent.mkdir(parents=True, exist_ok=True)   make folders.
#   float("12.5")              str -> float; raises ValueError if it can't.
#   log.debug("got %s", value) logging with %s placeholders (not f-strings),
#                              so the string is only built if it gets logged.
# ---------------------------------------------------------------------------
"""
import json
from pathlib import Path

from config import log


def ask_text(prompt):
    """Ask for a line of text. Keep asking while the answer is blank.

    Contract:
        ask_text("Your name: ")
            user types "  Ada  "            -> returns "Ada"
            user presses Enter (blank)      -> asks again
            user presses Ctrl+Z+Enter/Ctrl+C -> returns None  (means "quit")

    How I'd approach it:
        - `while True:` around everything.
        - Inside it, a `try:` with `answer = input(prompt)`.
        - `except (EOFError, KeyboardInterrupt):` then `print()` (moves to a
          new line) and `return None`.
        - After the try: `answer = answer.strip()`.
          `if answer:` (a non-empty str counts as True) then `return answer`.
        - Otherwise print a short hint and let the loop go round again.
        - Add `log.debug("ask_text got %r", answer)`. `%r` shows quotes, so
          you can see spaces.

        Generic example of the pattern (different data):
            while True:
                word = input("Say a word: ").strip()
                if word:
                    return word
                print("Please type something.")
    """
    answer = ""
    while not answer:
        try:
            answer = input(prompt)
        except(EOFError, KeyboardInterrupt):
            print()
            return None
        answer = answer.strip()
        log.debug("ask_text got %r", answer)

        if not answer:
            print("Please type something.")
    return answer


def ask_yes_no(question, default=False):
    """Ask a yes/no question until the answer is valid. Returns True or False.

    Contract:
        ask_yes_no("Record this expense?")
            prints  "Record this expense? [y/n] "
            "y", "Y", " yes ", "YES"   -> True
            "n", "no"                  -> False
            "maybe", ""                -> prints a hint and asks again
            Ctrl+Z+Enter / Ctrl+C      -> returns `default` (False unless the
                                          caller passed default=True)

    Why `default` matters: this guards real actions (recording an expense,
    saving a memory). If the user bails out, the safe answer is "no".

    How I'd approach it:
        - Same shape as ask_text, but test the cleaned answer with `in`:
              if answer in ("y", "yes"): return True
              if answer in ("n", "no"):  return False
        - Clean it with `.strip().lower()` first.
    """
    answer = ""
    while not answer:
        try:
            answer = input(f"{question} [y/n] ")
        except(EOFError, KeyboardInterrupt):
            print()
            return default
        answer = answer.strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please answer 'y' or 'n'.")
    


def ask_choice(question, choices):
    """Show a numbered list and return the chosen item (a str), or None on quit.

    Contract:
        ask_choice("Category?", ["meals", "lodging", "other"])
            prints:
                Category?
                  1. meals
                  2. lodging
                  3. other
            "2"          -> "lodging"   (numbers start at 1 for humans)
            "Other "     -> "other"     (typing the name also works)
            "7" / "abc"  -> hint, ask again
            Ctrl+C       -> None

    How I'd approach it:
        - Print the list once with
              `for number, item in enumerate(choices, start=1):`
              `    print(f"  {number}. {item}")`
        - Loop on input(). For the answer:
            * `if answer.isdigit():` then `index = int(answer) - 1` and check
              `0 <= index < len(choices)` before using `choices[index]`.
            * `elif answer.lower() in choices:` return that name.
        - The -1 turns the human's 1-based number into Python's 0-based index.
    """
    answer = ""
    for number, item in enumerate(choices, start=1):
        print(f"  {number}. {item}")
    while True:
        try:
            answer = input(f"{question} Choice (number or name): ")
        except(EOFError, KeyboardInterrupt):
            print()
            return None
        answer = answer.strip().lower()
        if answer.isdigit():
            index = int(answer) - 1
            if 0 <= index < len(choices):
                return choices[index]
        elif answer in [c.lower() for c in choices]:
            return answer
        
        print("Please choose a valid number or name.")



def read_json(path, default=None):
    """Read a JSON file. If it doesn't exist, return `default` instead.

    Contract:
        read_json("data/missing.json", default=[])      -> []
        read_json("data/m00_demo.json")                 -> the saved dict/list
        file exists but holds broken JSON               -> log a warning and
                                                           return default

    How I'd approach it:
        - `path = Path(path)` so callers can pass a str or a Path.
        - `if not path.exists(): return default`
        - `try:` + `with open(path, "r", encoding="utf-8") as f:` + `return json.load(f)`
        - `except json.JSONDecodeError as err:` then `log.warning(...)` and
          `return default`.
    """
    path = Path(path)
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as err:
        log.warning("Failed to read JSON from %s: %s", path, err)
        return default



def write_json(path, data):
    """Write `data` (a dict or list) to a JSON file, creating folders if needed.

    Contract:
        write_json("data/m00_demo.json", {"a": 1})  -> file holds {"a": 1}
        returns nothing (None)

    How I'd approach it:
        - `path = Path(path)` then `path.parent.mkdir(parents=True, exist_ok=True)`
        - `with open(path, "w", encoding="utf-8") as f:`
              `json.dump(data, f, indent=2)`
        - `log.info("wrote %s", path)`
    """
    path = Path(path)
    if path.parent:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            log.info("wrote %s", path)
    else:
        log.info("was not able to write the json at %s", path)
    

def parse_amount(text):
    """Turn money text into a float, or None if it isn't a number.

    Contract:
        parse_amount("12.50")      -> 12.5
        parse_amount("$1,234.00")  -> 1234.0
        parse_amount(" 56,00 ")    -> 56.0    (European decimal comma, no thousands)
        parse_amount("abc")        -> None
        parse_amount(42)           -> 42.0    (already a number is fine)

    You'll use this to check the model's output. The model is usually
    right, but your code must not crash when it isn't.

    How I'd approach it:
        - `if isinstance(text, (int, float)): return float(text)`
        - `cleaned = str(text).strip().replace("$", "")`
        - Comma rule (keep it simple):
            if "," in cleaned and "." in cleaned  -> commas are thousands: remove them
            elif "," in cleaned                   -> comma is the decimal point: replace with "."
        - `try: return float(cleaned)` / `except ValueError: return None`
    """
    if isinstance(text, (int, float)):
        return float(text)
    
    cleaned = str(text).strip().replace("$", "")
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(",", "")
    elif ("," in cleaned):  # european formatting
        cleaned = cleaned.replace(",", ".")
        
    try:
        return float(cleaned)
    except ValueError: return None