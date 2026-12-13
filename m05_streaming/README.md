# m05: Streaming responses

**Goal:**
- Show text as it is generated.
- Name every event in the stream.
- Rebuild tool input from its pieces.
- Measure time to first token.

**Builds on:** m00 (`ask_text`), m02 (`all_tools` for the tools demo).
**You edit:** `stream.py`.

## Acceptance checks

1. `python -m m05_streaming.run events` with "Say hello in five words" prints this order:
   - `message_start`
   - a `thinking` block (start, maybe deltas, stop)
   - a `text` block (start, text deltas, stop)
   - `message_delta stop_reason=end_turn`
   - `message_stop`
2. `python -m m05_streaming.run chat`:
   - Text appears word by word, not all at once.
   - Stats print a `first text` time well below `total`.
3. `python -m m05_streaming.run tools` with DEBUG on:
   - You see many `input_json_delta` pieces.
   - Your joined-and-parsed input equals the `final tool_use` input.
   - `stop_reason=tool_use`.
4. Ask for a long essay in `chat` and press Ctrl+C mid-stream. The program
   ends without a long traceback (catch `KeyboardInterrupt` in the right place).

## Exam concepts checklist

- [ ] Why stream: perceived latency (time to first token), and no HTTP timeouts with large `max_tokens`
- [ ] The event order: `message_start` → (`content_block_start` → `content_block_delta`* → `content_block_stop`)* → `message_delta` → `message_stop`
- [ ] Delta types: `text_delta`, `thinking_delta`, `input_json_delta`, `signature_delta`, `citations_delta`
- [ ] **`stop_reason` arrives in `message_delta`**, not `message_start` (where it is `None`)
- [ ] Tool input arrives as partial JSON strings. Join them, and parse only at `content_block_stop`
- [ ] `stream.get_final_message()` gives the same `Message` as a non-streaming call (use it for history)
- [ ] `eager_input_streaming` on a tool: faster tool input, but you validate it
- [ ] Errors can arrive mid-stream (an `error` event or an exception): handle partial output
- [ ] Thinking display: `"omitted"` by default on new models (empty thinking text); `"summarized"` to show it

## Self-check questions

1. Your UI shows nothing for 6 seconds, then the whole answer appears at once. Name two possible causes.
2. Why is `json.loads` on each `input_json_delta` a bug?
3. You read `stop_reason` from `message_start`. What value do you get, and what does an agent loop then do wrong?
4. When would you still use `messages.create` (non-streaming)?

## Docs

- Streaming: https://platform.claude.com/docs/en/build-with-claude/streaming
- Fine-grained tool streaming: https://platform.claude.com/docs/en/agents-and-tools/tool-use/fine-grained-tool-streaming
