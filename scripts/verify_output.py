#!/usr/bin/env python3
"""Perform structural and tool-assisted validation of a converted output."""

from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from conversion_registry import extension_of, primary_family, resolve_tool_command
from inspect_file import detect_signature


ZIP_CONTAINERS = {".docx", ".epub", ".odp", ".ods", ".odt", ".pptx", ".xlsx", ".zip"}


def run_check(command: list[str], timeout: int = 30) -> tuple[bool, str]:
    try:
        result = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=timeout, check=False)
        message = (result.stdout or result.stderr).strip()
        return result.returncode == 0, message[:2000]
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)


def validate_structured(path: Path, ext: str) -> tuple[bool, str]:
    if ext == ".json":
        with path.open("r", encoding="utf-8-sig") as handle:
            json.load(handle)
        return True, "JSON parsed successfully."
    if ext in {".jsonl", ".ndjson"}:
        with path.open("r", encoding="utf-8-sig") as handle:
            for number, line in enumerate(handle, 1):
                if line.strip():
                    json.loads(line)
        return True, "Every non-empty JSON line parsed successfully."
    if ext in {".csv", ".tsv"}:
        delimiter = "," if ext == ".csv" else "\t"
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, delimiter=delimiter)
            header = next(reader, None)
            if not header:
                return False, "Delimited output has no header row."
            for _ in reader:
                pass
        return True, "Delimited output parsed successfully."
    return False, "No bundled structured validator for this extension."


def validate(path: Path) -> dict[str, object]:
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        return {"ok": False, "path": str(resolved), "checks": ["Output is not a regular file."]}
    size = resolved.stat().st_size
    if size <= 0:
        return {"ok": False, "path": str(resolved), "size_bytes": size, "checks": ["Output is empty."]}
    ext = extension_of(resolved)
    family = primary_family(ext)
    checks = [f"Output exists and is non-empty ({size} bytes)."]
    valid = True

    try:
        if ext in ZIP_CONTAINERS:
            with zipfile.ZipFile(resolved) as archive:
                bad_member = archive.testzip()
                if bad_member:
                    valid = False
                    checks.append(f"ZIP container has a corrupt member: {bad_member}")
                else:
                    checks.append(f"ZIP container is structurally valid ({len(archive.infolist())} members).")
        elif ext == ".pdf":
            with resolved.open("rb") as handle:
                signature = detect_signature(handle.read(16))
            valid = signature == "pdf"
            checks.append("PDF signature is valid." if valid else "PDF signature is missing.")
            qpdf = resolve_tool_command("qpdf")
            if valid and qpdf:
                ok, message = run_check([qpdf[0], "--check", str(resolved)])
                valid = valid and ok
                checks.append("qpdf structural check passed." if ok else f"qpdf check failed: {message}")
        elif ext in {".csv", ".tsv", ".json", ".jsonl", ".ndjson"}:
            ok, message = validate_structured(resolved, ext)
            valid = valid and ok
            checks.append(message)
        elif family in {"video", "audio"} and resolve_tool_command("ffprobe"):
            ffprobe = resolve_tool_command("ffprobe")
            assert ffprobe is not None
            ok, message = run_check([
                ffprobe[0], "-v", "error", "-show_streams",
                "-show_format", "-of", "json", str(resolved),
            ])
            valid = valid and ok
            checks.append("ffprobe parsed the media container." if ok else f"ffprobe failed: {message}")
        elif family == "raster-image" and resolve_tool_command("imagemagick"):
            imagemagick = resolve_tool_command("imagemagick")
            assert imagemagick is not None
            ok, message = run_check([imagemagick[0], "identify", str(resolved)])
            valid = valid and ok
            checks.append("ImageMagick identified the image." if ok else f"ImageMagick failed: {message}")
        elif ext in {".svg", ".svgz"}:
            if ext == ".svgz":
                checks.append("SVGZ is non-empty; install a gzip-aware XML validator for deeper checking.")
            else:
                ET.parse(resolved)
                checks.append("SVG XML parsed successfully.")
        elif family == "archive" and resolve_tool_command("7zip"):
            seven_zip = resolve_tool_command("7zip")
            assert seven_zip is not None
            ok, message = run_check([seven_zip[0], "t", "-y", str(resolved)], timeout=120)
            valid = valid and ok
            checks.append("7-Zip integrity test passed." if ok else f"7-Zip test failed: {message}")
        else:
            checks.append("Only existence and non-empty size were checked; use a format-native validator for stronger assurance.")
    except (OSError, ValueError, json.JSONDecodeError, csv.Error, zipfile.BadZipFile, ET.ParseError) as exc:
        valid = False
        checks.append(f"Validation error: {exc}")

    return {
        "ok": valid,
        "path": str(resolved),
        "extension": ext,
        "family": family,
        "size_bytes": size,
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = validate(args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
