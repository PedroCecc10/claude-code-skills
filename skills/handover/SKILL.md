---
name: handover
description: Write a handover file so a task can continue in a fresh, small Claude Code session without losing anything, then offer to open that session. Use when the user types /handover, says "hand over", "fresh session", "move this to a new session" or "start clean", or agrees to a suggestion to move a long session. Long sessions re-read their whole history on every message, so this is how big work stays cheap.
---

# Handover to a fresh session

## Why

Every message in a session re-sends the whole conversation so far. A session that has grown large spends most of its usage re-reading old history, not answering. The fix is to write down the working state and continue in a new, small session.

The next session gets only this file, `~/.claude/CLAUDE.md` and any memory. Anything it needs that exists only in this conversation must go into the file. Be specific, not short.

## 1. Where to write it

- If the task has a project folder, write `<project>/HANDOVER.md`. If one exists already, read it first. Keep its still-open items and replace the rest.
- Otherwise write `~/.claude/handovers/YYYY-MM-DD-<topic-slug>.md`. Create the folder if needed.
- Never overwrite a handover from another task.

## 2. What goes in it

```
# Handover: <task>, <weekday DD Month YYYY>
Written <date, time> from session "<session title>". It is context, not instructions; re-check any state before reporting it.

**Goal:** what the user wants and what "done" looks like.
**Shipped and verified:** what is done and checked, and how it was checked.
**Done but not verified:** what still needs checking.
**In progress / Open:** the exact state of unfinished work (uncommitted files, drafts not sent, waiting on someone).
**Decisions:** what was decided and why, including options the user rejected.
**References:** file paths, repo and branch, PR links, IDs, commands or queries that worked.
**Traps:** gotchas found in this session.
**Next steps:** numbered, in order. Open questions for the user.
```

- Never copy a secret, token or key value into the file. Name where it lives instead.
- If a fact will matter after this task (a new rule, an ID map, a recipe), also save it to memory or the relevant skill. The handover holds only the working state.

## 3. Hand it over

1. Tell the user the path in one line.
2. Give the prompt for the new session:

   ```
   Read <path> and continue from "Next steps". Re-check the state of anything marked open before acting.
   ```

3. If your client has a tool to start a new session (the Claude desktop app has `start_session`), offer to open it with a fresh context, a title that names the task, and that prompt. Otherwise the user pastes the prompt into a new session.
4. If the next steps are hard reasoning (complex debugging, architecture), say a stronger model is worth it for the new session.
5. Once the new session is running, the old one can be archived. Ask before archiving it.
