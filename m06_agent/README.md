# m06: Agent construction

**Goal:** a working tool-using agent:
- the loop
- correct history handling
- every `stop_reason` handled
- guardrails (turn limit, approval, no half-written tool calls)

**Builds on:**
- m01: `get_text`
- m02: tools, `run_tool_calls`, approvals
- m05: `stream_reply`

**You edit:** `agent.py`.

## Acceptance checks

`python -m m06_agent.run`, then try:

1. **Hotel question:**
   - The log shows turn 1 → `lookup_policy` (+ `convert_currency`) → turn 2 → `end_turn`.
   - The answer is streamed.
   - `/history` shows thinking, text, tool_use, tool_result in the right order.
2. **Client dinner:** it looks up the meals policy and explains the wine.
3. **"Record my parking..."**:
   - You get the approval prompt.
   - Answer `y`: it's saved to `data/expenses.json`.
   - Answer `n`: nothing is saved, and the agent acknowledges it.
4. **"Record my lunch"**:
   - The agent calls `ask_user` for the missing details instead of inventing them.
5. **Guardrail test:** temporarily make `Agent(get_client(), max_turns=1)`. A
   tool question must stop with your "Stopped: ..." message.
6. **Follow-up:** after a question, ask "and in EUR?". The agent remembers
   the conversation (the history is working).

## Exam concepts checklist

- [ ] The agentic loop: call → `tool_use`? → run tools → append results → call again → `end_turn`
- [ ] Append the **full** `response.content` as the assistant turn; never edit earlier turns
- [ ] Every `tool_use` gets exactly one `tool_result`, all in one user message
- [ ] Each `stop_reason`, and the right reaction to it (`pause_turn`, `max_tokens` with a half-written tool call, `refusal`)
- [ ] Guardrails: a turn limit, approval gates for side effects, input validation, error results
- [ ] "Should this be an agent?": complexity, value, viability, cost of errors (a workflow is often enough)
- [ ] Manual loop vs SDK Tool Runner (`client.beta.messages.tool_runner`) vs Managed Agents vs Agent SDK: who runs the loop and who hosts it
- [ ] Refusal fallbacks: `fallbacks` with the `server-side-fallback-2026-07-01` beta (stretch below)

## Stretch: refusal fallbacks

On current models a safety decline comes back as `stop_reason: "refusal"`.
The server can retry automatically on another model:

```python
client.beta.messages.stream(..., betas=["server-side-fallback-2026-07-01"], fallbacks="default")
```

Copy `stream_reply` to `stream_reply_with_fallback`, use it in `Agent`, and
look for a `fallback` content block in `/history` when it fires. Batches
reject `fallbacks`. Why might that be?

## Self-check questions

1. You append only `get_text(final)` as the assistant turn. What breaks on the next call, and with what error?
2. The model stopped with `max_tokens` in the middle of a `record_expense` call. Why must you **not** run it?
3. Why is the turn limit counted in model calls, not tool calls?
4. Where should the approval check live: in the loop, or in the tool handler? What changes if you later move to the Tool Runner?
5. Describe a task from this course that should be a plain workflow, not an agent.

## Docs

- Implement tool use (the loop): https://platform.claude.com/docs/en/agents-and-tools/tool-use/implement-tool-use
- Building effective agents: https://www.anthropic.com/engineering/building-effective-agents
- Refusals and fallback: https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback
