"""The agent loop."""
from config import log
from m09_debug.broken_desk.context import build_system
from m09_debug.broken_desk.memory import MEMORY_TOOL, handle_memory
from m09_debug.broken_desk.streaming import stream_reply
from m09_debug.broken_desk.tools import TOOLS, run_tool_calls

MAX_TURNS = 8


def run(client, messages, user_text):
    """Run one user message to completion. `messages` is the shared history (modified)."""
    messages.append({"role": "user", "content": user_text})
    system = build_system()
    tools = TOOLS + [MEMORY_TOOL]

    for turn in range(MAX_TURNS):
        log.info("turn %d", turn + 1)
        final, stop_reason = stream_reply(client, messages, system, tools)

        text = "".join(block.text for block in final.content if block.type == "text")
        messages.append({"role": "assistant", "content": text})

        if stop_reason == "tool_use":
            results = run_tool_calls(final.content, extra_handlers={"memory": handle_memory})
            messages.append({"role": "user", "content": results})
            continue
        return text

    log.warning("hit MAX_TURNS")
    return "Stopped: too many turns."
