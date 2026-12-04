#!/usr/bin/env python3
"""Check that every SKILL.md under skills/ has valid frontmatter.

Rules checked:
- the file starts with a `---` line and the frontmatter is closed by another `---` line
- `name` is present, lowercase letters, digits and hyphens, at most 64 characters,
  and matches the skill's folder name
- `description` is present, not empty, and at most 1024 characters
- there is a body after the frontmatter
Unknown keys are reported as warnings, not errors.

Usage: python3 scripts/validate_skills.py [skills-dir]
Exits 1 if any skill fails. Needs only the Python 3 standard library.
"""
import pathlib
import re
import sys

KNOWN_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "model",
              "disable-model-invocation", "argument-hint"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def parse_frontmatter(text):
    """Return (dict of top-level keys, body) or raise ValueError."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("does not start with a '---' line")
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        raise ValueError("frontmatter is not closed with '---'")
    fields, key = {}, None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t" and key:  # continuation of a folded or nested value
            fields[key] += " " + line.strip()
            continue
        if ":" not in line:
            raise ValueError(f"cannot parse frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if key in fields:
            raise ValueError(f"duplicate key {key!r}")
        fields[key] = value
    return fields, "\n".join(lines[end + 1:])


def check(path):
    errors, warnings = [], []
    try:
        fields, body = parse_frontmatter(path.read_text(encoding="utf-8"))
    except ValueError as e:
        return [str(e)], []
    name = fields.get("name", "")
    desc = fields.get("description", "").strip(" >|")
    if not name:
        errors.append("missing 'name'")
    elif not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"bad name {name!r}: use lowercase letters, digits and hyphens, max 64")
    elif name != path.parent.name:
        errors.append(f"name {name!r} does not match folder {path.parent.name!r}")
    if not desc:
        errors.append("missing or empty 'description'")
    elif len(desc) > 1024:
        errors.append(f"description is {len(desc)} characters (max 1024)")
    if not body.strip():
        errors.append("no instructions after the frontmatter")
    for key in fields:
        if key not in KNOWN_KEYS:
            warnings.append(f"unknown key {key!r}")
    return errors, warnings


def main():
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "skills"
    files = sorted(root.glob("*/SKILL.md"))
    if not files:
        print(f"no SKILL.md files found under {root}")
        return 1
    failed = 0
    for f in files:
        errors, warnings = check(f)
        rel = f.relative_to(root.parent)
        print(f"{'FAIL' if errors else 'ok  '}  {rel}")
        for e in errors:
            print(f"      error: {e}")
        for w in warnings:
            print(f"      warning: {w}")
        failed += bool(errors)
    print(f"\n{len(files) - failed}/{len(files)} skills valid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
