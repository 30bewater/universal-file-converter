#!/usr/bin/env python3
"""Shared format and tool routing data for the bundled utilities."""

from __future__ import annotations

from pathlib import Path
import shutil


FORMAT_FAMILIES: dict[str, set[str]] = {
    "video": {
        ".3gp", ".avi", ".flv", ".m2ts", ".m4v", ".mkv", ".mov", ".mp4",
        ".mpeg", ".mpg", ".mts", ".mxf", ".ogv", ".ts", ".webm", ".wmv",
    },
    "audio": {
        ".aac", ".ac3", ".aif", ".aiff", ".alac", ".amr", ".flac", ".m4a",
        ".mp3", ".oga", ".ogg", ".opus", ".wav", ".wma",
    },
    "raster-image": {
        ".arw", ".avif", ".bmp", ".cr2", ".dng", ".exr", ".gif", ".hdr",
        ".heic", ".heif", ".ico", ".jpeg", ".jpg", ".nef", ".png", ".psd",
        ".raw", ".tif", ".tiff", ".webp",
    },
    "vector-image": {".ai", ".emf", ".eps", ".ps", ".svg", ".svgz", ".wmf"},
    "pdf": {".pdf", ".xps"},
    "document": {
        ".adoc", ".asciidoc", ".doc", ".docx", ".fodt", ".html", ".htm",
        ".ipynb", ".latex", ".markdown", ".md", ".odt", ".org", ".rst",
        ".rtf", ".tex", ".txt",
    },
    "spreadsheet": {".csv", ".fods", ".ods", ".tsv", ".xls", ".xlsx"},
    "presentation": {".odp", ".ppt", ".pptx"},
    "ebook": {".azw", ".azw3", ".epub", ".fb2", ".lit", ".lrf", ".mobi"},
    "archive": {
        ".7z", ".bz2", ".cab", ".gz", ".rar", ".tar", ".tbz2", ".tgz",
        ".txz", ".xz", ".zip", ".zst",
    },
    "structured-data": {
        ".arrow", ".db", ".json", ".jsonl", ".ndjson", ".parquet", ".sqlite",
        ".toml", ".xml", ".yaml", ".yml",
    },
    "3d": {".3ds", ".abc", ".blend", ".dae", ".fbx", ".glb", ".gltf", ".obj", ".ply", ".stl", ".usd", ".usdz"},
    "cad": {".brep", ".dwg", ".dxf", ".iges", ".igs", ".step", ".stp"},
    "font": {".eot", ".otf", ".ttf", ".woff", ".woff2"},
    "geospatial": {".gpkg", ".geojson", ".kml", ".kmz", ".shp", ".tif", ".tiff"},
}


TOOL_COMMANDS: dict[str, list[list[str]]] = {
    "ffmpeg": [["ffmpeg", "-version"]],
    "ffprobe": [["ffprobe", "-version"]],
    "imagemagick": [["magick", "-version"]],
    "inkscape": [["inkscape", "--version"]],
    "pandoc": [["pandoc", "--version"]],
    "libreoffice": [["soffice", "--version"], ["libreoffice", "--version"]],
    "7zip": [["7z"], ["7zz"]],
    "tar": [["tar", "--version"]],
    "pdftoppm": [["pdftoppm", "-v"]],
    "pdftotext": [["pdftotext", "-v"]],
    "pdfinfo": [["pdfinfo", "-v"]],
    "qpdf": [["qpdf", "--version"]],
    "ghostscript": [["gs", "--version"], ["gswin64c", "--version"], ["gswin32c", "--version"]],
    "calibre": [["ebook-convert", "--version"]],
    "blender": [["blender", "--version"]],
    "assimp": [["assimp", "version"]],
    "fontforge": [["fontforge", "--version"]],
    "freecad": [["FreeCADCmd", "--version"], ["freecadcmd", "--version"]],
    "gdal": [["gdal_translate", "--version"]],
    "ogr2ogr": [["ogr2ogr", "--version"]],
}


LOSSY_EXTENSIONS = {
    ".aac", ".amr", ".avif", ".gif", ".heic", ".heif", ".jpeg", ".jpg",
    ".m4a", ".mp3", ".mp4", ".ogg", ".opus", ".webm", ".webp",
}


def extension_of(path: str | Path) -> str:
    """Return a normalized extension, including common compound archives."""
    name = Path(path).name.lower()
    for compound in (".tar.gz", ".tar.bz2", ".tar.xz", ".tar.zst"):
        if name.endswith(compound):
            return compound
    return Path(name).suffix.lower()


def families_for_extension(ext: str) -> list[str]:
    """Return all plausible families for an extension."""
    normalized = ext.lower()
    if normalized in {".tar.gz", ".tar.bz2", ".tar.xz", ".tar.zst"}:
        return ["archive"]
    return [family for family, extensions in FORMAT_FAMILIES.items() if normalized in extensions]


def primary_family(ext: str) -> str:
    """Choose a stable primary family for routing."""
    families = families_for_extension(ext)
    if not families:
        return "unknown"
    priority = [
        "video", "audio", "raster-image", "vector-image", "pdf", "presentation",
        "spreadsheet", "ebook", "document", "archive", "structured-data", "3d",
        "cad", "font", "geospatial",
    ]
    return next((family for family in priority if family in families), families[0])


def candidate_tools(source_family: str, target_family: str, source_ext: str, target_ext: str) -> list[str]:
    """Return ordered engine candidates for a source/target pair."""
    media = {"video", "audio"}
    office = {"document", "spreadsheet", "presentation"}

    if source_family in media and target_family in media | {"raster-image"}:
        return ["ffmpeg"]
    if source_family == "raster-image" and target_family == "video":
        return ["ffmpeg"]
    if source_family == "raster-image" and target_family in {"raster-image", "pdf"}:
        return ["imagemagick"]
    if source_family == "vector-image" and target_family in {"vector-image", "raster-image", "pdf"}:
        return ["inkscape", "imagemagick"]
    if source_family == "pdf" and target_family == "raster-image":
        return ["pdftoppm", "imagemagick"]
    if source_family == "pdf" and target_ext == ".txt":
        return ["pdftotext"]
    if source_family == "pdf" and target_family == "pdf":
        return ["qpdf", "ghostscript"]
    if source_family in office and target_family in office | {"pdf"}:
        if source_ext in {".md", ".markdown", ".rst", ".tex", ".html", ".htm", ".org", ".adoc", ".asciidoc"}:
            return ["pandoc", "libreoffice"]
        return ["libreoffice", "pandoc"]
    if source_family in office and target_family == "ebook":
        return ["pandoc", "calibre"]
    if source_family == "ebook" and target_family in {"ebook", "document"}:
        return ["calibre", "pandoc"]
    if source_family == "ebook" and target_family == "pdf":
        return ["calibre", "pandoc"]
    if source_family == "archive" and target_family == "archive":
        return ["7zip", "tar"]
    if source_family in {"spreadsheet", "structured-data"} and target_family in {"spreadsheet", "structured-data"}:
        if source_ext in {".csv", ".tsv", ".json", ".jsonl", ".ndjson"} and target_ext in {".csv", ".tsv", ".json", ".jsonl", ".ndjson"}:
            return ["bundled-structured-converter"]
        return ["libreoffice", "python-data-stack"]
    if source_family == "3d" and target_family == "3d":
        return ["assimp", "blender"]
    if source_family == "cad" and target_family in {"cad", "3d", "vector-image"}:
        return ["freecad", "assimp", "inkscape"]
    if source_family == "font" and target_family == "font":
        return ["fontforge"]
    if source_family == "geospatial" and target_family == "geospatial":
        return ["gdal", "ogr2ogr"]
    return []


def resolve_tool_command(tool: str) -> tuple[str, list[str]] | None:
    """Resolve a logical tool name to an installed executable and version arguments."""
    for command in TOOL_COMMANDS.get(tool, []):
        executable = shutil.which(command[0])
        if executable:
            return executable, command[1:]
    return None
