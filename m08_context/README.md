# m08: Context engineering

**Goal:** decide what goes in the context window, in what order, what gets
cached, and what gets thrown away. Then measure the effect of each choice.

**Builds on:**
- m01: `get_text`
- m03: document blocks (optional stretch)
- m06/m07: the agent, for the context-editing stretch
- `c:\dev\claude_rag\retrieval.py`: your BM25 code, reused as-is

**You edit:** `context.py`.

## Acceptance checks

1. `python -m m08_context.run lint` (free):
   - It flags the time and the date in "bad prompt".
   - `breakpoints: 1`.
   - Decide, and write in a comment, whether the dates in the policy itself are a problem.
2. `python -m m08_context.run tokens` (free): RAG uses far fewer input tokens
   than long context. Write the numbers in a comment.
3. `python -m m08_context.run cache`:
   - Q1 shows `cache_write` > 0 and `cache_read` = 0.
   - Q2 and Q3 show `cache_read` > 0 and a small `input`.
   - Run it again after 6 minutes. What happened, and why? (TTL)
4. Break it on purpose: add `datetime.now()` to `BASE_PROMPT`, run `cache`,
   and check that `cache_read` stays 0. Then undo it.
5. **Stretch:**
   - Make the m06 `Agent` call `client.beta.messages.stream(..., **context_editing_kwargs())`.
   - Run a long session with many `lookup_policy` calls.
   - Look in the response for a sign that old tool results were cleared, and note the field names.

## Exam concepts checklist

- [ ] Caching is a **prefix match** on the exact bytes, in render order tools → system → messages
- [ ] Put stable content before the breakpoint and changing content after it. Max 4 breakpoints. Minimum prefix size per model
- [ ] Silent invalidators: timestamps, UUIDs, unsorted JSON, a changing tool list or order
- [ ] TTL: 5 minutes by default, `"ttl": "1h"` as an option; the write vs read price multipliers
- [ ] Reading `usage.cache_creation_input_tokens` / `cache_read_input_tokens`
- [ ] `count_tokens` before sending; it's model-specific (never use tiktoken)
- [ ] RAG (retrieve the top-k) vs long context (send everything): cost, latency, accuracy, citations
- [ ] Context editing (clears old tool results/thinking) vs compaction (summarizes) vs memory (persists outside the window)
- [ ] Just-in-time context: tools such as `lookup_policy` fetch on demand instead of preloading
- [ ] Context rot: more tokens isn't always better. Keep the window focused

## Self-check questions

1. Your cache hit rate is 0% even though the system prompt "never changes". List three things to check.
2. The policy is 1,600 tokens and each question is 20. When does long context + caching beat RAG, and when doesn't it?
3. Where would you put the cache breakpoint in a 30-turn agent conversation, and why?
4. Context editing cleared a tool result the model needed later. Which m07 feature limits the damage?
5. Explain the difference between `clear_tool_uses` and compaction in two sentences each.

## Docs

- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Token counting: https://platform.claude.com/docs/en/build-with-claude/token-counting
- Context editing: https://platform.claude.com/docs/en/build-with-claude/context-editing
- Compaction: https://platform.claude.com/docs/en/build-with-claude/compaction
- Effective context engineering: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
