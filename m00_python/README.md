# m00: The Python this course needs

**Goal:** write six small helper functions that later modules reuse. There are
no API calls here, only plain Python.

**You edit:** `helpers.py`. (`run.py` is done. It calls your functions.)

## What you'll practice

| Python | Where it shows up later |
|---|---|
| `input()` in a `while True:` loop with validation | asking the user to approve a tool call (m02, m06), "remember this?" (m07) |
| `try/except` for `EOFError`, `KeyboardInterrupt`, `ValueError` | every place a user or the model can send something unexpected |
| `with open(...)` plus `json.load` / `json.dump` | saving expenses (m02), batch ids (m04) |
| `pathlib.Path` | every file path in the course |
| `log.info(...)` | everywhere (see `config.py`) |

## Acceptance checks

```powershell
python -m m00_python.run
```

1. It asks for your name. A blank answer asks again, and `Ctrl+Z` then Enter (Windows) exits cleanly with no traceback.
2. It asks a yes/no question. `Y`, ` yes `, `n` and `NO` all work. `maybe` asks again.
3. It asks you to pick a category from a numbered list. `3` and `meals` both work. `9` asks again.
4. It writes `data/m00_demo.json`, reads it back, and prints the same data.
5. It parses `"12.50"`, `"$1,234.00"` and `"abc"` as `12.5`, `1234.0` and `None`.
6. With `$env:DESK_LOG_LEVEL="DEBUG"` you see your `log.debug` lines.

## Self-check questions

1. What does `input()` return when the user just presses Enter? What happens on Ctrl+Z?
2. Why `with open(...) as f:` instead of `f = open(...)`?
3. What's the difference between `json.load` and `json.loads`?
4. Why does a function return `None` for "no answer" instead of `""`?
5. What does `if __name__ == "__main__":` do?
