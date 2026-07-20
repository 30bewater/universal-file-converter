#!/usr/bin/env python3
"""Discover local conversion engines and report their versions."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

from conversion_registry import TOOL_COMMANDS, resolve_tool_command


def first_line(text: str) -> str:
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def probe(name: str) -> dict[str, object]:
    resolved = resolve_tool_command(name)
    if not resolved:
        aliases = [command[0] for command in TOOL_COMMANDS[name]]
        return {"name": name, "found": False, "commands": aliases}
    executable, version_args = resolved
    try:
        result = subprocess.run(
            [executable, *version_args],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=8,
            check=False,
        )
        version_text = first_line(result.stdout) or first_line(result.stderr)
        return {
            "name": name,
            "found": True,
            "path": executable,
            "version": version_text,
            "exit_code": result.returncode,
        }
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"name": name, "found": True, "path": executable, "error": str(exc)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="*", choices=sorted(TOOL_COMMANDS))
    parser.add_argument("--text", action="store_true", help="Print a compact human-readable table.")
    args = parser.parse_args()
    names = args.only or list(TOOL_COMMANDS)
    rows = [probe(name) for name in names]
    if args.text:
        for row in rows:
            state = "FOUND" if row["found"] else "MISSING"
            details = row.get("version") or row.get("path") or ", ".join(row.get("commands", []))
            print(f"{row['name']:<16} {state:<7} {details}")
    else:
        print(json.dumps({"python": sys.version.split()[0], "tools": rows}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
