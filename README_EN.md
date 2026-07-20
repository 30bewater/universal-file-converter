<p align="right">
  <a href="./README.md">简体中文</a> · <strong>English</strong>
</p>

# Universal File Converter

[![Agent Skill](https://img.shields.io/badge/Agent-Skill-6f42c1)](./SKILL.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

A portable, open-source Agent Skill that helps AI safely inspect, plan, convert, and validate video, audio, images, documents, archives, structured data, and specialist formats.

Instead of pretending that one converter can handle everything, this skill selects an appropriate local engine based on the input, target format, and actual machine capabilities. It also surfaces lossy conversion, layout, metadata, and compatibility risks before execution.

## Highlights

- Inspect real file characteristics instead of trusting extensions alone.
- Discover locally available conversion tools, codecs, plugins, and delegates.
- Plan a route based on the input, output, compatibility, and quality requirements.
- Preserve source files by default and reject unconfirmed destructive operations.
- Disclose lossy compression, layout, transparency, color, metadata, and schema changes.
- Validate generated outputs instead of treating a zero exit code as proof of success.
- Support single-file and batch workflows with per-file reporting.

## Coverage

| Family | Typical engines | Example tasks |
|---|---|---|
| Video and audio | FFmpeg, FFprobe | Transcode, remux, compress, extract audio, resize video |
| Raster and vector graphics | ImageMagick, Inkscape | PNG/JPEG/WebP/AVIF conversion, resizing, SVG rendering |
| Documents, Office, PDF, ebooks | Pandoc, LibreOffice, Poppler, qpdf, Calibre | Document export, PDF inspection, ebook conversion |
| Archives and structured data | 7-Zip, tar, Python | Extract, repack, convert CSV/TSV/JSON/JSONL |
| 3D, CAD, fonts, and GIS | Blender, Assimp, FreeCAD, FontForge, GDAL | Import, export, and migrate specialist formats |

Actual support depends on the operating system, installed software, tool versions, codecs, and plugins. The project does not promise impossible conversions for proprietary, encrypted, damaged, or DRM-protected formats.

## Installation

Install with the Skills CLI:

```bash
npx skills add https://github.com/30bewater/universal-file-converter --skill universal-file-converter
```

Alternatively, clone the repository and place the complete folder in the skills directory used by any Agent Skills-compatible client:

```bash
git clone https://github.com/30bewater/universal-file-converter.git
```

`agents/openai.yaml` contains optional UI metadata for OpenAI/Codex. Other Agent Skills clients may ignore it; the core workflow does not depend on that file.

## Usage

After installation, describe the desired result to your AI agent in natural language. For example:

```text
Convert this MOV file to a web-compatible MP4. Keep good visual quality while reducing its size.
```

```text
Batch-convert the PNG files in this folder to WebP, preserve transparency, and test one file first.
```

```text
Convert this DOCX to PDF, then verify the page count, fonts, and images.
```

```text
Inspect this dataset first, then convert JSONL to CSV without overwriting the source.
```

The agent follows an inspect → probe → plan → disclose risks → convert → validate → report workflow.

## Bundled utilities

The repository includes Python 3.10+ utilities for repeatable inspection, planning, structured-data conversion, and validation:

```bash
# Inspect an input file
python scripts/inspect_file.py INPUT

# Discover available conversion engines
python scripts/probe_tools.py --text

# Plan a route without performing the conversion
python scripts/plan_conversion.py INPUT OUTPUT --text

# Convert CSV, TSV, JSON, JSONL, or NDJSON
python scripts/convert_structured.py INPUT OUTPUT

# Validate a generated output
python scripts/verify_output.py OUTPUT
```

Most conversions other than structured-data transformations are performed by specialist applications installed on the machine. The skill safely selects, invokes, and validates those engines.

## Repository layout

```text
universal-file-converter/
├── SKILL.md                 # Core agent workflow and trigger description
├── agents/openai.yaml       # Optional OpenAI/Codex UI metadata
├── scripts/                 # Inspect, probe, plan, convert, and verify utilities
├── references/              # Format-specific guidance loaded on demand
├── README.md                # Default Chinese documentation
└── README_EN.md             # English documentation
```

## Safety principles

- Do not overwrite or delete source files by default.
- Do not bypass DRM, passwords, permissions, signatures, or security controls.
- Do not upload user files or install software without authorization.
- Treat untrusted files, macros, remote resources, and archive path traversal as security risks.
- Use format-aware inspection, representative sampling, or rendered output checks for high-value work.

Read [`SKILL.md`](./SKILL.md) for the complete agent instructions, [`LICENSE`](./LICENSE) for licensing, and [`NOTICE`](./NOTICE) for attribution. Issues and pull requests are welcome.
