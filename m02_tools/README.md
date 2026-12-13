# m02: Tool use and schema design

**Goal:**
- Design four tools.
- Run the model's tool calls safely, with a human approving the one that writes data.
- Compare the ways to get structured data back.

**Builds on:**
- m00: `ask_yes_no`, `read_json`, `write_json`
- m01: `get_text`, `validate_expense`, `CATEGORIES`

**You edit, in this order:**
1. `schemas.py`
2. `handlers.py`
3. `structured.py`

## Acceptance checks

1. `python -m m02_tools.run lint` prints `OK` for all four tools. Break one on
   purpose (remove `additionalProperties`) and check that lint catches it.
2. `python -m m02_tools.run compare` on `r02_taxi_eur.txt`:
   - B and C both return a valid expense.
   - D prints the 400 message about `tool_choice`.
3. `python -m m02_tools.run ask` with the suggested question:
   - The log shows **two or more tool calls in round 1** (parallel: `convert_currency` *and* `lookup_policy`).
   - Round 2 answers in USD and says the wine isn't claimable without approval.
4. Ask *"Record my coffee: Bean There Cafe, 10.54 USD, 2026-11-03"*:
   - You get the approval prompt.
   - Answer `n`: nothing is written, and the model's reply accepts that.
   - Answer `y`: the expense is added to `data/expenses.json`.
5. Ask *"Convert 10 XYZ to USD"*:
   - The tool result has `is_error: true`. Check the DEBUG log.
   - The model explains the problem instead of the program crashing.

## Exam concepts checklist

- [ ] Tool definition parts: `name`, `description`, `input_schema`, optional `strict`
- [ ] Descriptions are prompts: say *what*, *when to use it*, *what it returns*, *its limits*
- [ ] `enum`, nullable types and `required` in schema design; `strict: true` needs `additionalProperties: false`
- [ ] `tool_use` (from the model) → `tool_result` (from you), matched by `tool_use_id`
- [ ] All results from one turn go in **one** user message, to keep parallel tool use going
- [ ] Errors go back as `is_error: true` results, never by skipping the result
- [ ] `tool_choice`:
  - `auto` (the default) may or may not call a tool
  - `none` calls no tool
  - `any` and `tool` force a call, but **return a 400 on Opus 5.5 / Sonnet 5.5 / Fable 5.x**
- [ ] Structured outputs (`output_config.format`) vs a strict tool: data back vs an action
- [ ] Human-in-the-loop in two forms: approval gates in your code, and an `ask_user` tool the model can call
- [ ] `stop_reason == "tool_use"` means "run the tools and call again"

## Self-check questions

1. The model keeps calling `lookup_policy` with `"topic": "rules"`. What do you change, and in which file?
2. Why does `dispatch` return an error result instead of raising?
3. You need guaranteed JSON for a dashboard and don't want any side effect. Do you use B or C? Why?
4. What exactly happens if you send two `tool_result`s but the model made three `tool_use` calls?
5. A declined approval: is it `is_error: true`? Argue both sides, then pick one.

## Docs

- Tool use overview: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Implement tool use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use
- Structured outputs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
