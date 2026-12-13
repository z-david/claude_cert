# m09: Cumulative debug task

> **Do this module last.** Finish m01–m08 first. The bugs here are the
> mistakes those modules warn you about, and spotting them is the test.

`broken_desk/` is the whole Expense Desk squeezed into one app. I wrote it,
it looks reasonable, and it has **13 planted bugs** across these topics:
- prompt craft
- tool use and schemas
- multimodal
- batch
- streaming
- the agent loop
- memory
- caching

Some crash with an API error. Some crash in Python. Some fail **silently**
and give wrong answers, which are the dangerous ones.

**Rules:**
- Don't open `ANSWERS.md` until you've logged every bug you can find.
- Don't rewrite the app. Fix each bug with the **smallest** change that fixes the cause.
- One entry in `BUGLOG.md` per bug.

## How to hunt

Run the commands in this order. Each one goes deeper into the app.

```powershell
$env:DESK_LOG_LEVEL = "DEBUG"
python -m m09_debug.broken_desk.main memory-selftest                       # free
python -m m09_debug.broken_desk.main extract fixtures\receipts_text\r01_coffee.txt
python -m m09_debug.broken_desk.main extract fixtures\receipts_files\r02_taxi_eur.jpg
python -m m09_debug.broken_desk.main extract fixtures\receipts_files\r05_hotel_folio.pdf
python -m m09_debug.broken_desk.main cache
python -m m09_debug.broken_desk.main chat
    -> "What is the London hotel limit?"
    -> "What's the London hotel limit, and what is 245 GBP in USD?"
    -> "Convert 10 XYZ to USD"
    -> "My home currency is CAD. Remember that."
python -m m09_debug.broken_desk.main batch-submit     # then batch-wait, batch-results
```

## Diagnosis checklist (use it for every symptom)

1. **Which layer failed?** One of:
   - The API rejected the request (`anthropic.BadRequestError`, 400). Read `e.message`, because it names the field.
   - Python crashed (a traceback inside *your* code).
   - Nothing crashed, but the output is wrong.
2. **What did the request contain?** Log the `messages` you sent: roles, block types, ids.
3. **What came back?** In this order:
   - `stop_reason`
   - the block types in `response.content`
   - `usage` (including the cache fields)
   - `_request_id`
4. **Silent bugs:** compare what you *expected* (file name, amount, cache read) with what you *got*.
5. **After a fix,** re-run the same command and check that the symptom is gone, not just moved.

## BUGLOG.md format

Copy this block once per bug:

```
## Bug N: <short title>
- Command / prompt that showed it:
- Symptom (exact error or wrong output):
- Root cause (file:line, and the rule it breaks):
- Fix (what you changed):
- Course module that covers it:
```

## Then

Compare your log with `ANSWERS.md`. For every bug you missed, ask yourself
which part of the diagnosis checklist would have caught it.
