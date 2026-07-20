#!/usr/bin/env python3
"""Convert CSV, TSV, JSON, JSONL, and NDJSON without third-party packages."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


SUPPORTED = {".csv", ".tsv", ".json", ".jsonl", ".ndjson"}


def normalize_row(value: Any, index: int) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"Row {index} is {type(value).__name__}; expected a JSON object.")
    return {str(key): item for key, item in value.items()}


def read_rows(path: Path) -> list[dict[str, Any]]:
    ext = path.suffix.lower()
    if ext in {".csv", ".tsv"}:
        delimiter = "," if ext == ".csv" else "\t"
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, delimiter=delimiter)
            if reader.fieldnames is None:
                raise ValueError("Delimited input has no header row.")
            return [dict(row) for row in reader]
    if ext == ".json":
        with path.open("r", encoding="utf-8-sig") as handle:
            value = json.load(handle)
        if isinstance(value, dict):
            value = [value]
        if not isinstance(value, list):
            raise ValueError("JSON input must be an object or an array of objects.")
        return [normalize_row(item, index) for index, item in enumerate(value, 1)]
    if ext in {".jsonl", ".ndjson"}:
        rows: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8-sig") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                rows.append(normalize_row(json.loads(line), line_number))
        return rows
    raise ValueError(f"Unsupported input extension: {ext}")


def field_order(rows: list[dict[str, Any]]) -> list[str]:
    ordered: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row:
            if key not in seen:
                seen.add(key)
                ordered.append(key)
    return ordered


def cell_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def write_rows(handle: Any, ext: str, rows: list[dict[str, Any]]) -> None:
    if ext == ".json":
        json.dump(rows, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        return
    if ext in {".jsonl", ".ndjson"}:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
        return
    if ext in {".csv", ".tsv"}:
        fields = field_order(rows)
        if not fields:
            raise ValueError("Cannot write headerless CSV/TSV from an empty dataset.")
        delimiter = "," if ext == ".csv" else "\t"
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter=delimiter, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: cell_value(row.get(key)) for key in fields})
        return
    raise ValueError(f"Unsupported output extension: {ext}")


def convert(source: Path, target: Path, overwrite: bool) -> dict[str, Any]:
    source_resolved = source.expanduser().resolve()
    target_resolved = target.expanduser().resolve()
    if not source_resolved.is_file():
        raise FileNotFoundError(f"Input is not a regular file: {source_resolved}")
    if source_resolved == target_resolved:
        raise ValueError("Input and output resolve to the same path.")
    if source_resolved.suffix.lower() not in SUPPORTED or target_resolved.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Supported extensions: {', '.join(sorted(SUPPORTED))}")
    if target_resolved.exists() and not overwrite:
        raise FileExistsError(f"Output exists; pass --overwrite only with explicit authorization: {target_resolved}")
    target_resolved.parent.mkdir(parents=True, exist_ok=True)
    rows = read_rows(source_resolved)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            newline="",
            delete=False,
            dir=target_resolved.parent,
            prefix=f".{target_resolved.name}.",
            suffix=".tmp",
        ) as handle:
            temporary_path = Path(handle.name)
            write_rows(handle, target_resolved.suffix.lower(), rows)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_path, target_resolved)
        temporary_path = None
    finally:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()
    return {
        "ok": True,
        "source": str(source_resolved),
        "target": str(target_resolved),
        "rows": len(rows),
        "warning": "CSV and TSV store scalar cell text; nested values are serialized as compact JSON and scalar types may not round-trip.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(convert(args.input, args.output, args.overwrite), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError, csv.Error) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
