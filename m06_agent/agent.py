"""m06: the AGENT. A loop that keeps calling the model and running its tools
until the job is done, plus the guardrails that stop it running forever.

Reuses:
  m05 stream_reply()                   every model call streams
  m02 all_tools(), run_tool_calls()    the tools and their results
  m01 get_text()                       the final answer
  m00 (through m02's handlers)         approval prompts

This module has the course's only class. A class here is just a way to keep
four things together (client, settings, history and turn count) so each
method doesn't need them passed in again.

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   class Agent:
#       def __init__(self, client, ...):   runs once when you do Agent(client)
#           self.client = client           "self.x" = data stored on this agent
#           self.messages = []
#       def run(self, user_text):          a method: call it as agent.run("hi")
#           self.messages.append(...)
#
#   for turn in range(self.max_turns):  a loop with a built-in maximum.
#   for ... else:                       NOT needed. After the for loop ends
#                                       without `return`, just write the
#                                       "gave up" code underneath.
#
# API SHAPE: what the history looks like after one tool round
#
#   [{"role": "user",      "content": "Can I claim 56 EUR for a taxi?"},
#    {"role": "assistant", "content": final.content},   # ALL blocks: thinking, text, tool_use
#    {"role": "user",      "content": [tool_result, tool_result]},
#    {"role": "assistant", "content": final2.content}]  # thinking + the answer text
#
#   Append final.content AS IS (the SDK objects are fine). Never just the
#   text, and never edit earlier turns:
#     - dropping the tool_use blocks breaks the tool_use_id matching (400)
#     - thinking blocks must be passed back unchanged (current models check this)
#
# stop_reason values and what the loop does:
#   "tool_use"   -> run the tools, append the results, call again
#   "end_turn"   -> done: return the text
#   "pause_turn" -> server paused a long turn: append the content and call again
#   "max_tokens" -> cut off: don't run a half-written tool call; stop and report
#   "refusal"    -> declined for safety reasons: stop and report (see stop_details)
#   "stop_sequence" -> treat like end_turn
# ---------------------------------------------------------------------------
"""
from config import log
from m01_prompt.extract import get_text
from m02_tools.handlers import dispatch, run_tool_calls
from m02_tools.schemas import all_tools
from m05_streaming.stream import stream_reply


def build_agent_system_prompt():
    """Return the agent's system prompt.

    Contract: a str that covers:
      - Role: an expense assistant for employees.
      - Tool rules: lookup_policy before any policy claim; convert_currency for
        any money math; record_expense only when the user clearly asked to
        record something; ask_user when required facts are missing.
      - Honesty: if a tool errors, say so. Don't invent policy text.
      - Style: short answers, amounts with currency codes.

    Agent prompts describe JUDGMENT (when to act and when to ask), not just a
    format. Keep it under ~25 lines.
    """
    raise NotImplementedError("TODO m06: build_agent_system_prompt")


def decide_next_step(response):
    """Map a response to the loop's next step. Pure: no API call.

    Contract:
        stop_reason "tool_use"                    -> "run_tools"
        "end_turn" or "stop_sequence"             -> "done"
        "pause_turn"                              -> "continue"
        "max_tokens"                              -> "truncated"
        "refusal"                                 -> "refused"
        anything else                             -> log.warning(...) and return "done"

    Why a separate function: the agent's most important decision gets its own
    small function, which the testing module can check with a fake response.
    """
    raise NotImplementedError("TODO m06: decide_next_step")


class Agent:
    def __init__(self, client, system=None, tools=None, dispatch_func=None, max_turns=8):
        """Store settings and start an empty history.

        Contract:
            Agent(client)                     -> uses build_agent_system_prompt(), all_tools(), dispatch
            Agent(client, tools=[...], dispatch_func=my_dispatch)   (m07 does this)
            agent.messages == []

        How I'd approach it: one `self.x = ...` line per setting. For each
        optional one: `if system is None: system = build_agent_system_prompt()`.
        """
        raise NotImplementedError("TODO m06: Agent.__init__")

    def reset(self):
        """Forget the conversation (empty self.messages)."""
        raise NotImplementedError("TODO m06: Agent.reset")

    def run(self, user_text):
        """Handle one user message from start to finish. Return the final answer text.

        Contract:
            "What's the London hotel limit?"
                -> streams the answer; maybe 1-2 tool rounds; returns the text
            the model calls tools 8 times in a row (max_turns=8)
                -> returns "Stopped: reached the limit of 8 model calls." (log a warning)
            refusal   -> returns "The request was declined (category: <category>)."
            truncated -> returns the partial text + " [cut off: max_tokens]",
                         and does NOT run any tool_use in that response

        How I'd approach it:
            self.messages.append({"role": "user", "content": user_text})
            for turn in range(self.max_turns):
                log.info("agent turn %d", turn + 1)
                final, stats = stream_reply(self.client, self.messages, self.system, self.tools)
                self.messages.append({"role": "assistant", "content": final.content})
                step = decide_next_step(final)
                if step == "run_tools":
                    results = run_tool_calls(final, self.dispatch_func)
                    self.messages.append({"role": "user", "content": results})
                elif step == "continue":
                    pass   # just loop again
                elif step == "done": return get_text(final)
                ... truncated / refused ...
            log.warning(...); return "Stopped: ..."

        Note the order: the assistant turn is appended BEFORE you look at it.
        After this method returns, the history always ends with an assistant
        turn, so the next run() can append a user turn.
        """
        raise NotImplementedError("TODO m06: Agent.run")

    def history_summary(self):
        """Return a list of one-line strings describing self.messages (for /history).

        Contract:
            ["user: 'Can I claim...'",
             "assistant: thinking, text, tool_use(convert_currency), tool_use(lookup_policy)",
             "user: tool_result(ok), tool_result(ERROR)",
             "assistant: thinking, text"]

        Careful: content can be a str (your user text) OR a list (blocks).
        The blocks can be SDK objects (from the model: use block.type) OR
        dicts (your tool_results: use block["type"]).
        `isinstance(x, str)` and `isinstance(block, dict)` tell them apart.
        """
        raise NotImplementedError("TODO m06: Agent.history_summary")
