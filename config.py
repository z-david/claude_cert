"""Shared setup for every module. This file is COMPLETE. Read it, but you
don't need to change it.

It does four things:
  1. Loads your API key from claude_cert/.env (via python-dotenv).
  2. Sets up logging once, so every module can just `from config import log`.
  3. Holds the constants every module shares (model, folders).
  4. Shows the LOGGING PATTERN you will copy in your own code (log_response).

How to use it from any module:
    from config import get_client, log, MODEL, MAX_TOKENS, log_response
"""
import logging
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv

# ---------------------------------------------------------------- folders
PROJECT_ROOT = Path(__file__).resolve().parent
FIXTURES = PROJECT_ROOT / "fixtures"          # sample receipts + policy.md
RECEIPTS_TEXT = FIXTURES / "receipts_text"   # .txt receipts (m01, m04)
RECEIPTS_FILES = FIXTURES / "receipts_files"  # .png / .pdf receipts (m03, m04)
POLICY_FILE = FIXTURES / "policy.md"
DATA_DIR = PROJECT_ROOT / "data"              # expenses.json etc. (gitignored)
MEMORY_DIR = PROJECT_ROOT / "memories"        # m07 memory tool storage (gitignored)
BATCH_DIR = PROJECT_ROOT / "batch_out"        # m04 batch ids/results (gitignored)

# ---------------------------------------------------------------- API key
# Reads ANTHROPIC_API_KEY from claude_cert/.env if that file exists.
# If you signed in with `ant auth login` instead, you don't need .env at all.
load_dotenv(PROJECT_ROOT / ".env") 

# ---------------------------------------------------------------- model
# One place to change the model for the whole course.
# Opus 5.5 is the current default. Notes that matter for the exam AND this code:
#   - thinking is always on, so response.content usually starts with a
#     "thinking" block, NOT a "text" block. Never assume content[0] is text.
#   - temperature / top_p / top_k and assistant "prefill" are rejected (400).
#   - forced tool_choice ({"type": "any"} / {"type": "tool"}) is rejected (400).
MODEL = "claude-opus-5-5"
MAX_TOKENS = 16000          # room for thinking + answer on non-streaming calls

# ---------------------------------------------------------------- logging
# Change the level without editing code:
#   PowerShell:  $env:DESK_LOG_LEVEL = "DEBUG"; python -m m01_prompt.run
#   Git Bash:    DESK_LOG_LEVEL=DEBUG python -m m01_prompt.run
LOG_LEVEL = os.environ.get("DESK_LOG_LEVEL", "INFO").upper()

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s %(levelname)-5s %(message)s",
    datefmt="%H:%M:%S",
)
# Quiet the HTTP library unless we are debugging.
if LOG_LEVEL != "DEBUG":
    logging.getLogger("httpx").setLevel(logging.WARNING)

# THE logger. Every module does `from config import log` and then
# log.info(...) / log.debug(...) / log.warning(...) / log.error(...).
log = logging.getLogger("desk")


def get_client():
    """Return an Anthropic client.

    Every function in this course that calls the API takes `client` as a
    parameter instead of calling get_client() itself. That way the testing
    module can pass in a fake client. Only run.py files call get_client().
    """
    return anthropic.Anthropic()


def log_response(response, label="response"):
    """WORKED EXAMPLE of the logging pattern. Copy this style in your code.

    Logs the four things you will look at most when debugging:
      - stop_reason   (why the model stopped)
      - block types   (what came back: thinking / text / tool_use ...)
      - token usage   (cost + caching)
      - request id    (what Anthropic support asks you for)
    """
    # 1. A list of the block types, built with a plain for loop.
    block_types = []
    for block in response.content:
        block_types.append(block.type)

    # 2. usage fields can be missing/None on some responses, so use getattr
    #    with a default instead of crashing.
    usage = response.usage
    cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0
    cache_write = getattr(usage, "cache_creation_input_tokens", 0) or 0

    # 3. One INFO line you will always want, and one DEBUG line with detail.
    log.info(
        "%s: stop_reason=%s blocks=%s in=%s out=%s",
        label, response.stop_reason, block_types,
        usage.input_tokens, usage.output_tokens,
    )
    log.debug(
        "%s: cache_read=%s cache_write=%s request_id=%s",
        label, cache_read, cache_write, getattr(response, "_request_id", None),
    )
