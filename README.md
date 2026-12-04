# claude-code-skills

Three skills and one hook for Claude Code that keep long-running work in small, fresh sessions and keep Claude's notes up to date. Each one is a plain folder you copy into `~/.claude`. They were written for daily work and rewritten here so they make no assumptions about your projects.

## The problem

Every message in a Claude Code session re-sends the whole conversation so far. A session that has grown large spends most of its usage re-reading old history, not answering. Moving work to a new session is cheap, but only if nothing is lost on the way: the goal, what is done, what is open, and the traps found so far.

Two smaller problems sit next to it. Corrections you give Claude ("no, use X", "from now on, do Y") are lost when a session ends, so the same mistake comes back. And with many sessions a day, the sidebar becomes one long list.

## What is in here

| Piece | What it does | When it runs |
|---|---|---|
| [`skills/handover`](skills/handover/SKILL.md) | Writes a handover file with the goal, done and open work, decisions, references, traps and next steps, then gives the prompt for a fresh session (or opens it, in the desktop app). | When you type `/handover` or agree to move a long session. |
| [`skills/end-of-day`](skills/end-of-day/SKILL.md) | Reads every session active today, sorts the work into to do / waiting / parked / done, writes one handover per open workstream and a daily digest, then opens one fresh session per workstream and offers to archive the old ones. | When you type `/end-of-day`, once at the end of the working day. |
| [`skills/weekly-review`](skills/weekly-review/SKILL.md) | Extracts your own messages from the last 7 days, flags corrections and standing rules, and proposes numbered edits to memory notes, skills and `CLAUDE.md`. Changes nothing until you reply "apply". | When you type `/weekly-review`, or as a weekly scheduled task. |
| [`hooks/ask-chat-folder`](hooks/ask-chat-folder/ask_chat_folder.py) | Tells Claude to ask, on its first reply, which sidebar folder a new session belongs in, then files it there. Sessions started by another session go into their parent's folder without asking. | `SessionStart` hook, new desktop-app sessions only. |

The skills write handovers and digests to `~/.claude/handovers/` and `~/.claude/weekly-review/`. Nothing is sent anywhere.

`end-of-day` and the hook use the session and sidebar tools of the Claude desktop app. In the terminal, `end-of-day` still writes the digest and handovers and prints the prompts for the new sessions, and the hook stays silent.

## How a long session is handed over

```mermaid
flowchart TD
    A[Long session: every message re-reads the whole history] --> B{Natural break, or /handover}
    B --> C[Write handover file: goal, done, open, decisions, references, traps, next steps]
    C --> D[Prompt: read the handover and continue from Next steps]
    D --> E[Fresh session starts with a small context]
    E --> F[Re-check anything marked open before acting]
    F --> G[Continue the work]
    C --> H[Ask before archiving the old session]
```

At the end of the day, `end-of-day` does the same for every open workstream at once.

## Install

1. Clone this repository somewhere you keep tools.

2. Copy the skills you want into your skills folder:

   ```bash
   mkdir -p ~/.claude/skills
   cp -R skills/handover skills/end-of-day skills/weekly-review ~/.claude/skills/
   ```

3. For the hook, copy the script and register it:

   ```bash
   mkdir -p ~/.claude/hooks
   cp hooks/ask-chat-folder/ask_chat_folder.py ~/.claude/hooks/
   ```

   Then merge [`hooks/ask-chat-folder/settings-snippet.json`](hooks/ask-chat-folder/settings-snippet.json) into the `hooks` section of `~/.claude/settings.json`. Keep any hooks you already have.

4. Start a new session. The skills show up as `/handover`, `/end-of-day` and `/weekly-review`.

The scripts need only the Python 3 standard library.

## Check the skills

```bash
python3 scripts/validate_skills.py
```

It checks that every `SKILL.md` starts with frontmatter, that `name` is valid and matches its folder, and that `description` is present and not too long. It exits with 1 if any skill fails.

## Related

The hooks that measure where usage goes, and warn when a session has grown large enough to hand over, are in a separate repository: `claude-usage-ledger`.

## Limits

- The transcript format in `~/.claude/projects/` is not a public API and can change between Claude Code versions. `extract_week.py` reads it.
- The desktop app's session and sidebar tools can change. The skills say what to do when they are missing.

## License

MIT. See [LICENSE](LICENSE).
