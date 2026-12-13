# m04: Batch processing

**Goal:** extract all 10 receipts (text, image and PDF) in one Message Batch,
then match every result back to its file **by `custom_id`**.

**Builds on:**
- m00: JSON files
- m01: `get_text`, `validate_expense`
- m02: the schema and system prompt
- m03: `build_file_message`

**You edit:** `batch.py`.

## Acceptance checks

1. `python -m m04_batch.run preview` lists 10 requests with unique ids, for
   example `r02_taxi_eur_jpg  blocks=['image', 'text']`. **This costs nothing.
   Get it right before you submit.**
2. `submit` asks before spending money, then saves `batch_out/last_batch.json`.
3. `status` shows `in_progress` and then `ended`. Close your terminal in
   between and it still works (the id is saved in a file).
4. `results` prints one line per input file in **input order**, even though
   the API returned them in another order. Log the order the API used and
   compare.
5. Experiment: break ONE request (for example, give the `.jpg` the wrong
   `media_type`) and submit again. Is the whole batch rejected by `create`,
   or does just that one id come back `errored` from `results`? Write down
   which kinds of mistakes get caught at which stage. Your `report` must
   handle both cases.

## Exam concepts checklist

- [ ] When to batch: no user is waiting, many independent requests, 50% cheaper
- [ ] When **not** to: interactive chat, streaming, a chain where step 2 needs step 1's answer
- [ ] Lifecycle: `create` → poll `retrieve` (`in_progress` / `canceling` / `ended`) → `results`
- [ ] Usually under 1 hour, at most 24h; results kept 29 days; up to 100,000 requests / 256 MB
- [ ] `custom_id`: unique, `[a-zA-Z0-9_-]{1,64}`, and **the only safe way to join results**
- [ ] Result types: `succeeded`, `errored`, `canceled`, `expired`. Retry only what makes sense
- [ ] Each request takes the same `params` as `messages.create` (vision, tools, caching all work); `stream`, `speed` and `fallbacks` don't
- [ ] Prompt caching inside batches: identical shared prefix (system prompt and schema) across requests

## Self-check questions

1. You zip your input list with the results list. Why does this pass a test with 3 receipts and silently break in production?
2. An `errored` result says `invalid_request_error`. Should you resubmit it unchanged? What about `expired`?
3. Your manager wants each receipt's answer "as soon as it's ready". Is a batch right?
4. How would you combine prompt caching with this batch, and what must be identical across requests?

## Docs

- Batch processing: https://platform.claude.com/docs/en/build-with-claude/batch-processing
