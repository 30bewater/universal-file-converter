#!/usr/bin/env python3
"""Inspect a file without modifying it."""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import sys
from pathlib import Path

from conversion_registry import extension_of, families_for_extension, primary_family


def detect_signature(data: bytes) -> str | None:
    signatures = (
        (b"%PDF-", "pdf"),
        (b"\x89PNG\r\n\x1a\n", "png"),
        (b"\xff\xd8\xff", "jpeg"),
        (b"GIF87a", "gif"),
        (b"GIF89a", "gif"),
        (b"fLaC", "flac"),
        (b"OggS", "ogg"),
        (b"ID3", "mp3"),
        (b"PK\x03\x04", "zip-container"),
        (b"7z\xbc\xaf\x27\x1c", "7z"),
        (b"Rar!\x1a\x07", "rar"),
        (b"\x1f\x8b", "gzip"),
        (b"BZh", "bzip2"),
        (b"\xfd7zXZ\x00", "xz"),
        (b"SQLite format 3\x00", "sqlite"),
        (b"\x1aE\xdf\xa3", "matroska-or-webm"),
    )
    for prefix, label in signatures:
        if data.startswith(prefix):
            return label
    if len(data) >= 12 and data[:4] == b"RIFF":
        riff_type = data[8:12]
        return {b"WAVE": "wav", b"AVI ": "avi", b"WEBP": "webp"}.get(riff_type, "riff")
    if len(data) >= 12 and data[4:8] == b"ftyp":
        return "iso-base-media"
    if data.startswith(b"{\\rtf"):
        return "rtf"
    return None


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect(path: Path, include_hash: bool = False) -> dict[str, object]:
    resolved = path.expanduser().resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"Input does not exist: {resolved}")
    if not resolved.is_file():
        raise ValueError(f"Input is not a regular file: {resolved}")
    with resolved.open("rb") as handle:
        header = handle.read(64)
    ext = extension_of(resolved)
    mime, encoding = mimetypes.guess_type(resolved.name)
    result: dict[str, object] = {
        "path": str(resolved),
        "name": resolved.name,
        "size_bytes": resolved.stat().st_size,
        "extension": ext,
        "mime_guess": mime,
        "content_encoding_guess": encoding,
        "signature": detect_signature(header),
        "families": families_for_extension(ext),
        "primary_family": primary_family(ext),
    }
    if include_hash:
        result["sha256"] = sha256(resolved)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--hash", action="store_true", help="Include SHA-256 (slower for large files).")
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.path, args.hash), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
