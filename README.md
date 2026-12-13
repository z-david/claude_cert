# Claude Developer Certification Practice: "Expense Desk"

You build one small app, one module at a time: an assistant that reads receipts
(as text, images and PDFs), records them as expenses, and answers questions
about an expense policy. Each module adds one certification topic and reuses
the code you wrote in the modules before it.

**You write the logic.** Every function is a stub. Each one has a docstring with
a contract (what goes in, what comes out) and a **"How I'd approach it"** section
that names the Python you'll need, with a small example on *different* data.
There are no hidden solutions. The one exception is m09, the debug module: I
wrote that code and planted bugs in it for you to find.

## Roadmap

| # | Folder | Topic | Reuses |
|---|---|---|---|
| 00 | `m00_python/` | The Python this course needs: `input()` loops, JSON files, `try/except`, logging | none |
| 01 | `m01_prompt/` | **Prompt craft**: system prompt, XML tags, few-shot, output format, no prefill | m00 |
| 02 | `m02_tools/` | **Tool use and schema design**: schemas, `strict`, `tool_choice`, `tool_result`, `is_error`, human approval | m00, m01 |
| 03 | `m03_multimodal/` | **Multimodal**: image + PDF blocks, `media_type`, citations | m01, m02 |
| 04 | `m04_batch/` | **Batch**: Message Batches, `custom_id`, polling, results by id | m01, m02, m03 |
| 05 | `m05_streaming/` | **Streaming**: event order, deltas, partial tool JSON, final message | m01 |
| 06 | `m06_agent/` | **Agent construction**: the agentic loop, stop reasons, guardrails | m00, m02, m05 |
| 07 | `m07_memory/` | **Agent memory**: the memory tool, path safety, cross-session recall | m00, m06 |
| 08 | `m08_context/` | **Context engineering**: caching, token counting, RAG vs long context, context editing | m02, m06, `../claude_rag` |
| 09 | `m09_debug/` | **Cumulative debug task**: a broken app with ~13 planted bugs | all of the above |

Do them in order. Each module's README lists its goal, acceptance checks, exam
concepts and self-check questions.

## Setup (once)

From `c:\dev\claude_cert` in PowerShell:

```powershell
python -m venv .venv                       # already done for you
.venv\Scripts\Activate.ps1                 # do this in every new terminal
pip install -r requirements.txt            # already done for you
python fixtures\make_fixtures.py           # already done: draws the PNG/JPG/PDF receipts
```

API credentials: run `ant auth login` (browser sign-in, no key to copy), **or**
copy `.env.example` to `.env` and put your key in it. `.env` is gitignored.

## How to run a module

Always run from the `claude_cert` folder with `python -m`:

```powershell
python -m m00_python.run
python -m m01_prompt.run
```

`-m` means "run this as a module". It is what lets `m02_tools` do
`from m01_prompt.extract import ...` and `from config import log`.

To see more logging detail: `$env:DESK_LOG_LEVEL = "DEBUG"` before running.

## The "expense" dict: one shape every module agrees on

Many functions take or return this dict. Keep it exactly like this:

```python
{
    "merchant": "Bean There Cafe",   # str
    "date": "2026-11-03",            # str "YYYY-MM-DD", or None if unknown
    "total": 10.54,                  # float, in the receipt's own currency
    "currency": "USD",               # str, 3-letter ISO code
    "category": "meals",             # one of CATEGORIES below
    "notes": "large latte + muffin"  # str, may be ""
}
CATEGORIES = ["meals", "lodging", "ground_transport", "airfare", "office_supplies", "other"]
```

## Rules every stub follows (so the testing module can test your code)

1. **Functions that call the API take `client` as their first parameter.**
   They never call `get_client()` themselves. Only `run.py` files do that.
   Later, a test can pass in a fake client and check what you sent.
2. **Pure logic is kept separate from I/O.** Building a prompt, parsing a
   response and checking a schema are their own functions. They don't call
   the API, read the keyboard or touch files, so they are easy to test.
3. **Nothing runs when a file is imported.** Code that does work lives in
   functions, and `run.py` calls them under `if __name__ == "__main__":`.
4. **Log, don't print, for diagnostics.** Use `log.info` / `log.debug` from
   `config.py` (see `log_response` there for the pattern). Use `print` only for
   what the user is supposed to read.

## The model and what it changes

`config.py` sets `MODEL = "claude-opus-5-5"`. Change it in that one place if you
want. With this model, three things the exam may ask about behave differently
from older tutorials:

- **Thinking is always on.** `response.content` usually starts with a
  `thinking` block, so `response.content[0].text` is a bug.
- **No prefill, no `temperature`.** Ending `messages` with an assistant turn,
  or sending `temperature`, returns a 400.
- **No forced tool choice.** `tool_choice={"type": "any"}` or `{"type": "tool", ...}`
  returns a 400. Module m02 shows what to use instead.

## Docs

- Messages API: https://platform.claude.com/docs/en/build-with-claude/working-with-messages
- Prompt engineering: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- Tool use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
