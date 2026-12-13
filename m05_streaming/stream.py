"""m05: STREAMING. Show the reply as it is written, and understand every event.

m06 (agent) calls stream_reply() for every model call, so get it solid.

# ---------------------------------------------------------------------------
# PYTHON YOU'LL USE HERE
#
#   with client.messages.stream(...) as stream:    a context manager: the
#       for event in stream: ...                   connection closes when the
#                                                  `with` block ends, even on errors.
#   print(text, end="", flush=True)   no newline, and show it NOW
#                                     (otherwise Python buffers the output).
#   time.perf_counter()               a precise clock for measuring durations.
#   A dict of lists/strings keyed by block index:
#       partial = {}                  partial[index] = partial.get(index, "") + piece
#   A function passed as an argument (a "callback"):
#       def stream_reply(..., on_text=print_text): ... on_text(piece)
#
# API SHAPE: the event ORDER for one response
#
#   message_start                       event.message (id, model, usage.input_tokens)
#   content_block_start  index=0        event.content_block.type: "thinking" | "text" | "tool_use"
#   content_block_delta  index=0 (many) event.delta.type:
#                                           "thinking_delta"   -> event.delta.thinking
#                                           "text_delta"       -> event.delta.text
#                                           "input_json_delta" -> event.delta.partial_json  (tool input, in PIECES)
#                                           "signature_delta"  (thinking signature: ignore)
#                                           "citations_delta"  (citations: ignore here)
#   content_block_stop   index=0
#   ... the same for index=1, 2 ...
#   message_delta                       event.delta.stop_reason  <- the stop reason arrives HERE
#                                       event.usage.output_tokens
#   message_stop
#
#   The Python SDK ALSO yields its own helper events between those:
#   "text", "thinking", "input_json", "signature", "citation". They repeat
#   what the raw deltas already said. In this module, handle the RAW events
#   above and skip the helpers, so you learn the actual protocol.
#
#   After the loop:  final = stream.get_final_message()  -> a normal Message,
#   exactly like messages.create() would have returned.
# ---------------------------------------------------------------------------
"""
import json
import time

from config import MAX_TOKENS, MODEL, log, log_response

SDK_HELPER_EVENTS = ("text", "thinking", "input_json", "signature", "citation")

STREAM_MAX_TOKENS = 64000   # streaming can use a big max_tokens without HTTP timeouts


def print_text(piece):
    """Default on_text callback: print a piece of text immediately, with no newline."""
    raise NotImplementedError("TODO m05: print_text  (one line: print(..., end='', flush=True))")


def describe_event(event):
    """Return a one-line description of a RAW stream event, or None for SDK helper events.

    Pure function. You'll use it to log, and m09 will make you read these lines.

    Contract (examples):
        message_start         -> "message_start model=claude-opus-5-5 input_tokens=412"
        content_block_start   -> "content_block_start [1] tool_use name=lookup_policy"
                                 "content_block_start [0] thinking"
        content_block_delta   -> "content_block_delta [1] text_delta 'Hel'"
                                 "content_block_delta [2] input_json_delta '{\"topic\": \"al'"
        content_block_stop    -> "content_block_stop [1]"
        message_delta         -> "message_delta stop_reason=tool_use output_tokens=88"
        message_stop          -> "message_stop"
        event.type in SDK_HELPER_EVENTS -> None

    How I'd approach it:
        - `kind = event.type`, then an if/elif chain on kind.
        - Inside content_block_delta, a second if/elif on `event.delta.type`.
        - `!r` in an f-string shows quotes: f"{event.delta.text!r}"
        - For long deltas, cut them: `text[:40]`
    """
    raise NotImplementedError("TODO m05: describe_event")


def stream_reply(client, messages, system=None, tools=None, on_text=print_text):
    """Stream one model call. Return (final_message, stats_dict).

    Contract:
        - Calls on_text(piece) for each text_delta, as it arrives.
        - Logs describe_event(...) for every raw event at DEBUG level.
        - Builds each tool_use's input from its input_json_delta pieces (keyed
          by block index). At that block's content_block_stop, json.loads the
          joined string and log it.
          Don't json.loads a partial string. It isn't valid JSON until the
          block stops.
        - Records the stop_reason seen in message_delta.
        - Returns (stream.get_final_message(), stats) where stats is:
            {"first_text_seconds": 0.83 or None,   # time until the first text_delta
             "total_seconds": 4.1,
             "events": 57,                          # raw events only
             "stop_reason_from_delta": "end_turn"}
        - log_response(final_message, "stream")

    Request details:
        - Only pass `system` and `tools` when they aren't None (build a kwargs
          dict). Sending tools=None is an error.
              kwargs = {"model": MODEL, "max_tokens": STREAM_MAX_TOKENS, "messages": messages}
              if system is not None: kwargs["system"] = system
              ...
              with client.messages.stream(**kwargs) as stream:
          (`**kwargs` unpacks the dict into keyword arguments.)

    How I'd approach it:
        start = time.perf_counter(); partial_json = {}; tool_block_indexes = set()
        with client.messages.stream(**kwargs) as stream:
            for event in stream:
                if event.type in SDK_HELPER_EVENTS: continue
                stats["events"] += 1
                log.debug(describe_event(event))
                if event.type == "content_block_start" and event.content_block.type == "tool_use": ...
                elif event.type == "content_block_delta": ... text_delta / input_json_delta ...
                elif event.type == "content_block_stop" and event.index in tool_block_indexes: ...
                elif event.type == "message_delta": ...
            final = stream.get_final_message()

    Exam extra: with `"eager_input_streaming": True` on a tool definition,
    the tool input streams as it's generated instead of in one burst at the
    end. The server then no longer validates it, so your code must.
    """
    raise NotImplementedError("TODO m05: stream_reply")
