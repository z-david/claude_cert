"""m07: AGENT MEMORY with the memory tool. Facts that survive a new session.

The memory tool is an Anthropic-defined, CLIENT-SIDE tool:
  - You declare it with just {"type": "memory_20250818", "name": "memory"}
    (no description and no schema: the API supplies those).
  - The API automatically tells the model to check its memory first.
  - The model sends commands (view, create, str_replace, insert, delete,
    rename) on paths under "/memories". YOUR code runs them, here against
    real files in claude_cert/memories/.

SECURITY IS THE EXAM POINT: every path comes from the model and must be
treated as untrusted. "/memories/../config.py" must NOT reach config.py.

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   Path.resolve()                      makes a path absolute and collapses "..".
#   real.is_relative_to(MEMORY_DIR.resolve())   True only if real is inside it.
#   path.is_file() / path.is_dir() / path.exists()
#   path.read_text(encoding="utf-8") / path.write_text(text, encoding="utf-8")
#   path.rename(new_path), path.unlink() (delete a file), shutil.rmtree(dir)
#   text.splitlines()                   lines without the "\n"s.
#   text.count(old)                     how many times old appears.
#   text.replace(old, new, 1)           replace the first occurrence only.
#   f"{number:6d}\t{line}"              right-aligned in 6 characters, then a TAB.
#   lines.insert(index, item)           put an item into a list at a position.
#   path.rglob("*")                     every file and folder underneath.
#
# API SHAPE: tool_use.input per command (from the docs)
#   {"command": "view",        "path": "/memories" | "/memories/x.md", "view_range": [1, 10] (optional)}
#   {"command": "create",      "path": "/memories/x.md", "file_text": "..."}
#   {"command": "str_replace", "path": "...", "old_str": "...", "new_str": "..." (optional: "" if missing)}
#   {"command": "insert",      "path": "...", "insert_line": 2, "insert_text": "..."}
#   {"command": "delete",      "path": "..."}
#   {"command": "rename",      "old_path": "...", "new_path": "..."}
# ---------------------------------------------------------------------------
"""
import shutil
from pathlib import Path

from config import MEMORY_DIR, log
from m00_python.helpers import ask_yes_no
from m02_tools.handlers import dispatch
from m02_tools.schemas import all_tools
from m06_agent.agent import Agent, build_agent_system_prompt

MEMORY_TOOL = {"type": "memory_20250818", "name": "memory"}
VIRTUAL_ROOT = "/memories"


def to_real_path(virtual_path):
    """Map a model path like "/memories/prefs.md" to a real Path inside MEMORY_DIR.

    Contract:
        "/memories"                 -> MEMORY_DIR
        "/memories/prefs.md"        -> MEMORY_DIR / "prefs.md"
        "/memories/a/b.md"          -> MEMORY_DIR / "a" / "b.md"
        "/etc/passwd"               -> raise ValueError("path must start with /memories")
        "/memories/../config.py"    -> raise ValueError("path escapes the memory directory")
        "/memoriesX/a"              -> raise ValueError (a prefix match alone is NOT enough!)

    How I'd approach it:
        - Check `virtual_path == VIRTUAL_ROOT or virtual_path.startswith(VIRTUAL_ROOT + "/")`
        - `rest = virtual_path[len(VIRTUAL_ROOT):].lstrip("/")`
        - `real = (MEMORY_DIR / rest).resolve()`
        - `if not real.is_relative_to(MEMORY_DIR.resolve()): raise ValueError(...)`
        - Make sure MEMORY_DIR exists: `MEMORY_DIR.mkdir(parents=True, exist_ok=True)`
    The string check is not enough on its own; the resolve() check is the
    real guard. Keep both.
    """
    raise NotImplementedError("TODO m07: to_real_path")


def number_lines(text, view_range=None):
    """Return text with 6-wide line numbers and a TAB, 1-based. Pure.

    Contract:
        number_lines("a\\nb")               -> "     1\\ta\\n     2\\tb"
        number_lines("a\\nb\\nc", [2, 3])   -> "     2\\tb\\n     3\\tc"
        number_lines("a\\nb\\nc", [2, -1])  -> lines 2 to the end
    """
    raise NotImplementedError("TODO m07: number_lines")


def human_size(num_bytes):
    """Return a size like the docs show. Pure.

    Contract: 512 -> "512", 1536 -> "1.5K", 2_500_000 -> "2.4M"
    (divide by 1024; one decimal place: f"{value:.1f}K")
    """
    raise NotImplementedError("TODO m07: human_size")


def cmd_view(tool_input):
    """Directory: list it. File: show it with line numbers.

    Contract (return strings from the docs):
        dir  -> "Here're the files and directories up to 2 levels deep in /memories, "
                "excluding hidden items and node_modules:\\n4.0K\\t/memories\\n1.2K\\t/memories/prefs.md"
                (paths in the listing are VIRTUAL paths, never C:\\...)
        file -> "Here's the content of /memories/prefs.md with line numbers:\\n     1\\t..."
        missing -> raise ValueError("The path /memories/x does not exist. Please provide a valid path.")

    An empty store must not error: "view /memories" on first use lists just the root.
    For a virtual path from a real one:
        VIRTUAL_ROOT + "/" + real.relative_to(MEMORY_DIR.resolve()).as_posix()
    """
    raise NotImplementedError("TODO m07: cmd_view")


def cmd_create(tool_input):
    """Create (or overwrite) a file. Return "File created successfully at: <path>".

    The docs say both "error if it exists" and "overwrite" are valid choices.
    Pick one, and write your reason in a comment.
    Create parent folders with `real.parent.mkdir(parents=True, exist_ok=True)`.
    """
    raise NotImplementedError("TODO m07: cmd_create")


def cmd_str_replace(tool_input):
    """Replace old_str with new_str. old_str must appear EXACTLY once.

    Contract:
        found once     -> "The memory file has been edited."
        not a file     -> ValueError("The path <p> does not exist. Please provide a valid path.")
        found 0 times  -> ValueError("No replacement was performed, old_str `<old>` did not appear verbatim in <p>.")
        found 2+ times -> ValueError("No replacement was performed. Multiple occurrences of old_str `<old>`. Please ensure it is unique")
    `new_str` may be missing: use tool_input.get("new_str", "").
    """
    raise NotImplementedError("TODO m07: cmd_str_replace")


def cmd_insert(tool_input):
    """Insert insert_text AFTER line insert_line (0 = at the top).

    Contract:
        ok        -> "The file <p> has been edited."
        bad line  -> ValueError("Invalid `insert_line` parameter: <n>. It should be within the range of lines of the file: [0, <n_lines>]")
    """
    raise NotImplementedError("TODO m07: cmd_insert")


def cmd_delete(tool_input):
    """Delete a file or folder. Refuse to delete the root itself.

    Contract: "Successfully deleted <p>"; root -> ValueError("Cannot delete the /memories directory");
    missing -> ValueError("The path <p> does not exist")
    """
    raise NotImplementedError("TODO m07: cmd_delete")


def cmd_rename(tool_input):
    """Rename old_path to new_path. Never overwrite. Refuse to rename the root.

    Contract: "Successfully renamed <old> to <new>"; missing source or existing
    destination -> ValueError with the docs' messages. BOTH paths go through
    to_real_path.
    """
    raise NotImplementedError("TODO m07: cmd_rename")


COMMANDS = {
    # "view": cmd_view,   <- fill in all six
}


def handle_memory(tool_input):
    """Run one memory command. Return (text, is_error). Never raises.

    Same pattern as m02's dispatch: look up the command, call it, and turn a
    ValueError into ("Error: ...", True). Log every command at INFO level.
    Unknown command -> ("Error: unknown memory command '<x>'", True)
    """
    raise NotImplementedError("TODO m07: handle_memory")


def approve_memory_write(tool_input):
    """Human-in-the-loop for memory: ask before WRITING. Return True to allow.

    Contract:
        view                         -> True without asking (reading is harmless)
        create / str_replace / insert -> show the path and the new text, then
                                         ask_yes_no("Allow Claude to remember this?")
        delete / rename              -> ask_yes_no(...) too
    """
    raise NotImplementedError("TODO m07: approve_memory_write")


def memory_dispatch(name, tool_input):
    """The dispatcher the memory agent uses. Return (text, is_error).

    Contract:
        name == "memory" and approved -> handle_memory(tool_input)
        name == "memory", declined    -> ("The user did not allow this memory change.", False)
        any other name                -> m02's dispatch(name, tool_input)
    """
    raise NotImplementedError("TODO m07: memory_dispatch")


def memory_system_prompt():
    """Return the agent system prompt PLUS memory rules.

    Contract: build_agent_system_prompt() + "\\n\\n" + rules that say:
      - REMEMBER: stable preferences and facts about the user (home currency,
        department or cost center, usual hotel city, a policy exception
        they were granted).
      - DON'T REMEMBER: individual receipts (those go through record_expense),
        anything secret (card numbers, passwords), one-off chatter.
      - Keep one small file per topic, e.g. /memories/user_profile.md, and
        update it instead of creating new ones.
    This is "what goes in memory vs what goes in retrieval/data" (an exam topic).
    """
    raise NotImplementedError("TODO m07: memory_system_prompt")


def build_memory_agent(client):
    """Return an m06 Agent wired for memory.

    Agent(client, system=memory_system_prompt(),
          tools=all_tools() + [MEMORY_TOOL], dispatch_func=memory_dispatch)
    """
    raise NotImplementedError("TODO m07: build_memory_agent")
