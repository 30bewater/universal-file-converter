#!/usr/bin/env python3
"""Plan a conversion without executing it."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from conversion_registry import (
    LOSSY_EXTENSIONS,
    candidate_tools,
    extension_of,
    primary_family,
    resolve_tool_command,
)


def tool_available(tool: str) -> bool:
    if tool == "bundled-structured-converter":
        return True
    if tool == "python-data-stack":
        return False
    return resolve_tool_command(tool) is not None


def build_plan(source: Path, target: Path) -> dict[str, object]:
    source_resolved = source.expanduser().resolve()
    target_resolved = target.expanduser().resolve()
    if not source_resolved.exists() or not source_resolved.is_file():
        raise FileNotFoundError(f"Input is not a regular file: {source_resolved}")
    source_ext = extension_of(source_resolved)
    target_ext = extension_of(target_resolved)
    if not target_ext:
        raise ValueError("Output must have an extension so the target format is explicit.")
    source_family = primary_family(source_ext)
    target_family = primary_family(target_ext)
    tools = candidate_tools(source_family, target_family, source_ext, target_ext)
    candidates = [
        {"name": tool, "available": tool_available(tool)}
        for tool in tools
    ]
    recommended = next((item["name"] for item in candidates if item["available"]), None)

    risks: list[str] = []
    if target_resolved == source_resolved:
        risks.append("Output resolves to the input path; choose a distinct output unless in-place work was explicitly requested.")
    if target_resolved.exists():
        risks.append("Output already exists; do not overwrite without explicit authorization.")
    if target_ext in LOSSY_EXTENSIONS and source_ext != target_ext:
        risks.append("The target commonly uses lossy encoding; confirm acceptable quality and metadata loss.")
    if source_family in {"document", "presentation", "spreadsheet", "pdf", "ebook"} and source_ext != target_ext:
        risks.append("Layout, fonts, formulas, macros, annotations, links, or pagination may not survive exactly.")
    if source_family in {"spreadsheet", "structured-data"} and target_family in {"spreadsheet", "structured-data"} and source_ext != target_ext:
        risks.append("Schema, scalar types, null representation, numeric precision, dates, nested values, or multiple sheets may change.")
    if source_family == "archive" and target_family == "archive":
        risks.append("Archive conversion is extract-and-repack; permissions, timestamps, links, encryption, or comments may change.")
    if source_family in {"3d", "cad", "font", "geospatial"}:
        risks.append("Specialist formats may lose units, materials, layers, coordinate systems, hinting, or proprietary features.")
    if source_family == "unknown" or target_family == "unknown":
        risks.append("At least one format is unknown to the registry; inspect it and choose a specialist engine manually.")
    if tools and recommended is None:
        risks.append("No preferred conversion engine was detected on this machine.")
    if not tools:
        risks.append("No safe automatic route is registered for this source/target pair.")

    return {
        "source": str(source_resolved),
        "target": str(target_resolved),
        "source_extension": source_ext,
        "target_extension": target_ext,
        "source_family": source_family,
        "target_family": target_family,
        "candidate_tools": candidates,
        "recommended_tool": recommended,
        "risks": risks,
        "ready": bool(recommended) and target_resolved != source_resolved,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--text", action="store_true")
    args = parser.parse_args()
    try:
        plan = build_plan(args.input, args.output)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    if args.text:
        print(f"Route: {plan['source_family']} -> {plan['target_family']}")
        print(f"Recommended: {plan['recommended_tool'] or 'none'}")
        for risk in plan["risks"]:
            print(f"WARNING: {risk}")
    else:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0 if plan["ready"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
