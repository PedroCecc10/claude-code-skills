#!/usr/bin/env python3
"""SessionStart hook: in a new Claude desktop-app session, tell Claude to ask which sidebar
folder (group) the session belongs in, then file it there.

Why: with dozens of sessions a day the sidebar turns into one long list, and finding last
week's work means scrolling. Asking once, at the start, costs one click and keeps it sorted.

Fires only for brand-new sessions (source == "startup") in the desktop app with a person
present. Stays silent for terminal `claude`, resumed or compacted sessions, and unattended
runs such as scheduled tasks. Needs only the Python 3 standard library.

To turn it off, remove the SessionStart entry from ~/.claude/settings.json.
"""
import json
import os
import sys

try:
    data = json.load(sys.stdin)
except Exception:
    data = {}

if data.get("source", "startup") != "startup":
    sys.exit(0)
if os.environ.get("CLAUDE_CODE_ENTRYPOINT") != "claude-desktop":
    sys.exit(0)
if os.environ.get("CLAUDE_CODE_SESSION_ATTENDED", "1") != "1":
    sys.exit(0)

INSTRUCTION = """[chat-folder] The user files every new session in a sidebar folder.
On your FIRST reply in this session, before any other work:
1. Load the sidebar tools list_groups and move_sessions (with ToolSearch if they are deferred) and call list_groups.
2. If this session was started by another Claude session (its first message is a brief or handoff from a session, or it has a linked parent), do NOT ask: move it into the parent's folder if the parent has one, then go on.
3. Otherwise ask ONE question: "Which folder should this session go in?" Options: the existing folder that best fits the request first, marked "(Recommended)", then up to 2 other likely folders, then "New folder". Keep it to that single question.
4. Move it with move_sessions(["self"], group_id). For "New folder" or a typed name, create_group with that name (ask for the name only if none was given), then move.
5. Then do what the user asked, without mentioning the folder again.
If the sidebar tools are not available, skip all of this silently."""

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": INSTRUCTION,
    }
}))
