# ANSWERS: Broken Desk (SPOILERS)

STOP. Only read this after you've logged every bug you can find in BUGLOG.md.
Scroll down to read the answers.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

.

## Summary table

| # | File | Topic | Kind | Bug |
|---|---|---|---|---|
| 1 | prompts.py `build_messages` | prompt craft | API 400 | Assistant **prefill** `{"role": "assistant", "content": "{"}` as the last message |
| 2 | prompts.py `extract_text_receipt` | prompt craft | Python crash | `response.content[0].text`: block 0 is a **thinking** block |
| 3 | tools.py `EXPENSE_SCHEMA` | schema design | API 400 / per-request batch error | `strict: True` (and structured outputs) need `"additionalProperties": False` |
| 4 | tools.py `extract_with_tool` | tool_choice | API 400 | Forced `tool_choice={"type": "tool", ...}` is rejected on Opus 5.5 |
| 5 | tools.py `run_tool_calls` | tool use | API 400 | `"tool_use_id": block.name` must be `block.id` |
| 6 | tools.py `run_tool_calls` | tool use | API 400 | A failing tool is skipped (`continue`), leaving a `tool_use` with no `tool_result` |
| 7 | files.py `image_block` | multimodal | API 400 | `media_type` hard-coded to `image/png`; the `.jpg` receipt is JPEG |
| 8 | batch.py `collect` | batch | **SILENT** | Results `zip`ped with input paths **by position**; results come back in any order |
| 9 | streaming.py `stream_reply` | streaming | Python crash (parallel tools only) | One `tool_json` buffer shared by all tool blocks; the 2nd parse sees `{...}{...}` ("Extra data") |
| 10 | streaming.py `stream_reply` | streaming | **SILENT** | `stop_reason` read from `message_start` (always `None`); it arrives in `message_delta` |
| 11 | agent.py `run` | agent loop | API 400 | Assistant turn stored as **text only**; drops `tool_use` (and thinking) blocks |
| 12 | memory.py `to_real_path` | memory security | **SILENT / security** | No `resolve()` + containment check, so `/memories/../config.py` escapes |
| 13 | context.py `build_system` | caching | **SILENT / cost** | `datetime.now()` in a system block *before* the cache breakpoint, so every request has a new prefix and never gets a cache read |

## Details and minimal fixes

### 1. Prefill (prompts.py)
- **Symptom:** `extract r01_coffee.txt` → `BadRequestError` about the final assistant message / prefill not being supported.
- **Fix:** drop the assistant message, and drop the `"{" +` in `json.loads`.
- **Better:** pass `output_config={"format": {"type": "json_schema", "schema": EXPENSE_SCHEMA}}` (after fix 3) so the reply text is guaranteed JSON.
- **Rule:** m01. On current models the format comes from the prompt or structured outputs, never from prefill.

### 2. content[0] (prompts.py)
- **Symptom (after fix 1):** `AttributeError: 'ThinkingBlock' object has no attribute 'text'`.
- **Fix:** `"".join(b.text for b in response.content if b.type == "text")`, which is m01's `get_text`.

### 3. strict schema without additionalProperties (tools.py)
- **Symptom:** a 400 that names `additionalProperties` when `RECORD_TOOL` is sent (extract, chat). In the batch, structured-output requests fail too.
- **Fix:** add `"additionalProperties": False` to `EXPENSE_SCHEMA`.
- **Rule:** m02 `check_tool_definition` flags this.

### 4. Forced tool_choice (tools.py)
- **Symptom:** a 400 saying tool_choice `tool`/`any` isn't supported for this model.
- **Fix:** remove `tool_choice` (it defaults to auto). The user text already says "Record the expense...", and `strict` keeps the input valid. Keep the `None` return for the case where no tool was called.
- **Alternative:** structured outputs instead of a tool.

### 5. tool_use_id = name (tools.py)
- **Symptom (in chat, after 9 and 10):** a 400 that says a `tool_result` refers to an unknown `tool_use` id.
- **Fix:** `"tool_use_id": block.id`.

### 6. Skipped failing tool (tools.py)
- **Symptom:** "Convert 10 XYZ to USD" → the log shows `tool convert_currency failed`, then a 400 about `tool_use` ids without `tool_result` blocks.
- **Fix:** in the `except`, append `{"type": "tool_result", "tool_use_id": block.id, "content": f"Error: {err}", "is_error": True}`.
- **Also:** catch specific errors (`ValueError, KeyError`), not bare `Exception`.

### 7. Wrong media_type (files.py)
- **Symptom:** `extract r02_taxi_eur.jpg` → a 400 that says the image doesn't match the given media type.
- **Fix:** choose the type from the suffix (`.jpg`/`.jpeg` → `image/jpeg`, `.png` → `image/png`, ...). This is m03 `guess_media_type`.
- **Note:** `.png` files work, which is why this survives a quick test.

### 8. Positional batch results (batch.py)  (silent)
- **Symptom:** `batch-results` prints rows where the file name doesn't match the expense. For example, `r01_coffee.txt` shows the hotel folio's 606.50 GBP. DEBUG shows the API's result order isn't 0, 1, 2...
- **Fix:** key by id:
  ```python
  by_id = {r.custom_id: r for r in results}
  for number, path in enumerate(state["paths"]):
      result = by_id.get(f"receipt_{number}")
  ```
  Handle a missing id too. Better still, make the custom_id readable from the file name (m04 `make_custom_id`) and save an id→path map.

### 9. Shared partial-JSON buffer (streaming.py)
- **Symptom:** "What is the London hotel limit?" (one tool) works. "...and what is 245 GBP in USD?" (two parallel tools) crashes with `json.decoder.JSONDecodeError: Extra data`.
- **Fix:** keep a buffer per block index (`tool_json = {}`; `tool_json[event.index] = tool_json.get(event.index, "") + event.delta.partial_json`), and parse only that index at its `content_block_stop`.
- **Simplest of all:** read `block.input` from `stream.get_final_message()`.

### 10. stop_reason from message_start (streaming.py)  (silent)
- **Symptom:** in chat, the agent says something like "Let me look that up." and then stops. No tool runs and nothing crashes. The `log_response` line shows `stop_reason=tool_use`, but the agent behaved as if it were finished.
- **Fix:** take it from `message_delta` (`event.delta.stop_reason`), or just use `final.stop_reason` after `get_final_message()`.
- **Rule:** m05. `message_start.message.stop_reason` is always `None`.

### 11. Text-only assistant turn (agent.py)
- **Symptom (after 9, 10 and 5):** the second call in a tool round returns a 400 saying a `tool_result` has no matching `tool_use` in the previous message (or an empty-text-block error when the model wrote no text).
- **Fix:** `messages.append({"role": "assistant", "content": final.content})`.
- **Why:** the full content includes the `tool_use` blocks the results refer to, and the thinking blocks the API expects back unchanged.

### 12. Memory path traversal (memory.py)  (silent, security)
- **Symptom:** `memory-selftest` shows `OUTSIDE` for `/memories/../config.py` and `/memories/../../Windows/win.ini`.
- **Fix:**
  ```python
  real = (MEMORY_DIR / rest).resolve()
  if not real.is_relative_to(MEMORY_DIR.resolve()):
      raise ValueError("path escapes the memory directory")
  ```
  Also tighten the prefix check to `== "/memories" or startswith("/memories/")`, so `/memoriesX` is rejected.
- **Rule:** m07.
- **Also note:** `handle_memory` raises on errors, and `run_tool_calls` (once bug 6 is fixed) turns that into an `is_error` result. That's correct.

### 13. Timestamp before the cache breakpoint (context.py)  (silent, cost)
- **Symptom:** `cache` shows `cache_write` > 0 on **both** questions and `cache_read: 0`. The prefix includes the current second, so it never matches.
- **Fix:** delete the time block, or move anything that changes after the last breakpoint (into the user message).
- **Rule:** m08 `find_cache_breakers`.

## Not bugs (simplifications you may have flagged; good catch, but they're on purpose)
- The memory backend supports only view/create/str_replace, and its directory listing doesn't follow the documented format. Unsupported commands return error results, which is acceptable.
- `record_expense` calls `input()` directly instead of m00's helpers (no EOF handling). It's a robustness issue, not a planted bug.
- There's no turn-limit message to the user beyond the return value.
