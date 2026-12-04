#!/usr/bin/env python3
"""Pull your own messages from the last N days of Claude Code sessions into one Markdown digest.

Reads ~/.claude/projects/*/*.jsonl (one file per session) and keeps only what you typed: no tool
output, no system reminders, no pasted blocks, no subagent messages. Messages that look like
corrections or standing rules are flagged. Output size is capped so the review stays cheap.

Usage: python3 extract_week.py [--days 7] [--out PATH]
Default output: ~/.claude/weekly-review/digest-YYYY-MM-DD.md (or $WEEKLY_REVIEW_DIR).
Needs only the Python 3 standard library.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import time

PROJECTS = pathlib.Path.home() / '.claude' / 'projects'
OUT_DIR = pathlib.Path(os.environ.get('WEEKLY_REVIEW_DIR', pathlib.Path.home() / '.claude' / 'weekly-review'))

# Words that usually mean "you got it wrong" or "from now on".
FLAG = re.compile(r"(?i)\b(no[,.!]|not what|wrong|instead|actually|don'?t|do not|stop|never|always|remember|"
                  r"from now on|why did|i said|i told|that'?s not|mistake|broke|didn'?t work)\b")
NOISE = re.compile(r'(?s)<system-reminder>.*?</system-reminder>|<task-notification>.*?</task-notification>|'
                   r'<pasted_content[^>]*>.*?</pasted_content[^>]*>')
SKIP_START = ('<command-', '<local-command', '<scheduled-task', '[SYSTEM NOTIFICATION', 'Caveat:',
              'Base directory for this skill:', 'Your response above was cut off',
              'This session is being continued')
PER_MSG, PER_CHAT, TOTAL = 500, 40, 150_000


def user_texts(path, since_iso):
    """Return (session title, [(timestamp, text), ...]) for the user's own messages."""
    title, out = None, []
    with open(path, errors='replace') as fh:
        for line in fh:
            if '"user"' not in line and '"custom-title"' not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get('type') == 'custom-title':
                title = d.get('customTitle') or title
                continue
            if d.get('type') != 'user' or d.get('isSidechain'):
                continue
            c = (d.get('message') or {}).get('content')
            if isinstance(c, list):
                c = '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
            if not isinstance(c, str):
                continue
            c = NOISE.sub(' [pasted text omitted] ' if '<pasted_content' in c else ' ', c).strip()
            if not c or c.startswith(SKIP_START):
                continue
            ts = d.get('timestamp', '')
            if ts and ts < since_iso:
                continue
            out.append((ts[:16].replace('T', ' '), c))
    return title, out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--days', type=int, default=7)
    ap.add_argument('--out')
    a = ap.parse_args()

    since = time.time() - a.days * 86400
    since_iso = dt.datetime.fromtimestamp(since, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M')
    today = dt.date.today().isoformat()
    out = pathlib.Path(a.out) if a.out else OUT_DIR / f'digest-{today}.md'
    out.parent.mkdir(parents=True, exist_ok=True)

    chats = sorted((p for p in PROJECTS.glob('*/*.jsonl') if p.stat().st_mtime >= since),
                   key=lambda p: p.stat().st_mtime)
    parts, flagged_total, msgs_total = [], 0, 0
    for p in chats:
        title, msgs = user_texts(p, since_iso)
        if not msgs:
            continue
        flagged = [m for m in msgs if FLAG.search(m[1])]
        flagged_total += len(flagged)
        msgs_total += len(msgs)
        # Keep every flagged message (up to a cap), plus a few plain ones for context.
        keep = flagged[:PER_CHAT] + [m for m in msgs if m not in flagged][:max(0, 8 - len(flagged))]
        keep.sort()
        lines = [f'\n## {title or "(untitled)"}  ·  {p.stem}  ·  {len(msgs)} messages, {len(flagged)} flagged']
        for ts, text in keep:
            mark = '**[flag]** ' if FLAG.search(text) else ''
            t = text if len(text) <= PER_MSG else text[:PER_MSG] + ' …'
            lines.append(f'- {ts} {mark}' + t.replace('\n', ' '))
        parts.append('\n'.join(lines))

    # Memory notes touched this week, across all projects, so the review doesn't re-propose them.
    mem_changed = sorted({f.name for f in PROJECTS.glob('*/memory/*.md') if f.stat().st_mtime >= since})
    head = [f'# Weekly review digest, {today} (last {a.days} days)',
            f'{len(parts)} sessions with your messages, {msgs_total} messages, '
            f'{flagged_total} flagged as possible corrections or rules.',
            f'Memory notes already changed this week ({len(mem_changed)}): ' + (', '.join(mem_changed) or 'none')]
    body = '\n'.join(head) + '\n' + '\n'.join(parts)
    if len(body) > TOTAL:
        body = body[:TOTAL] + '\n\n[digest cut at the size cap]'
    out.write_text(body)
    print(f'{out}  ({len(body):,} chars; {len(parts)} sessions, {msgs_total} messages, {flagged_total} flagged)')


if __name__ == '__main__':
    main()
