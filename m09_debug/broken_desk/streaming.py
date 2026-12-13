"""Streamed model calls."""
import json

from config import MODEL, log, log_response


def stream_reply(client, messages, system, tools):
    """Stream one call, printing text live. Returns (final_message, stop_reason)."""
    stop_reason = None
    tool_json = ""

    with client.messages.stream(
        model=MODEL,
        max_tokens=64000,
        system=system,
        tools=tools,
        messages=messages,
    ) as stream:
        for event in stream:
            if event.type == "message_start":
                stop_reason = event.message.stop_reason
            elif event.type == "content_block_delta":
                if event.delta.type == "text_delta":
                    print(event.delta.text, end="", flush=True)
                elif event.delta.type == "input_json_delta":
                    tool_json += event.delta.partial_json
            elif event.type == "content_block_stop":
                if tool_json:
                    log.info("tool input: %s", json.loads(tool_json))
        final = stream.get_final_message()

    print()
    log_response(final, "stream")
    return final, stop_reason
