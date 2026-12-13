# m07: Agent memory

**Goal:** give the m06 agent long-term memory with the **memory tool**, which
your code backs with files in `claude_cert/memories/`. Make it safe against
path traversal, and let the user approve every write.

**Builds on:**
- m00: `ask_yes_no`
- m02: `dispatch`, `all_tools`
- m06: `Agent`, `build_agent_system_prompt`

**You edit:** `memory_store.py`. Write the pure helpers first:
1. `to_real_path`
2. `number_lines`
3. `human_size`

Then write the commands.

## Acceptance checks

1. Before any API call, check `to_real_path` in a Python shell (`python`, then `from m07_memory.memory_store import to_real_path`):
   - `"/memories/../config.py"` and `"/memoriesX/a"` both raise `ValueError`.
   - `"/memories/a/b.md"` works.
2. `python -m m07_memory.run` and follow the script it prints:
   - In step 1, the agent first **views** `/memories` (the API told it to), then asks to create a file. You approve it.
   - `/memories` shows a small, tidy file (not the whole conversation).
   - After `/new`, the agent answers the cost-center question **from memory**, and converts to CAD without being told the currency again.
3. Decline a memory write. Nothing changes on disk, and the agent carries on.
4. Tell it your card number. It shouldn't try to save it (and you'd decline if it did).

## Exam concepts checklist

- [ ] Memory tool = Anthropic-defined, **client-side**: `{"type": "memory_20250818", "name": "memory"}`, no schema
- [ ] The six commands and their input fields; the result strings matter because the model reads them
- [ ] The API adds a "view your memory first" instruction automatically
- [ ] **Path traversal:** validate every path, `resolve()` it, and check it stays inside the root
- [ ] What to store in memory vs a database (`record_expense`) vs retrieval (`lookup_policy`)
- [ ] Memory persists across sessions; conversation history doesn't
- [ ] Privacy: no secrets in memory; per-user folders in a multi-user app; expiry of old memories
- [ ] Memory + context editing / compaction for long-running agents (m08)

## Self-check questions

1. Show an input that gets past a `startswith("/memories")` check but not your `resolve()` check.
2. Two users share this app. What changes in `to_real_path`?
3. Why does `view` of a missing file return an *error result* instead of crashing your program?
4. Your agent wrote 40 memory files in a week. Which prompt line and which code change would you add?
5. When should the agent *not* use memory and just keep things in the conversation?

## Docs

- Memory tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- Effective context engineering: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
