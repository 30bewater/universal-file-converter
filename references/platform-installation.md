# Platform and installation guidance

Use this reference only after `scripts/probe_tools.py` shows a required engine is missing. Ask before installing software or changing system configuration.

## Portable discovery

Executable names can differ by platform:

| Capability | Common executables |
|---|---|
| Media | `ffmpeg`, `ffprobe` |
| Raster image | `magick` |
| Vector image | `inkscape` |
| Documents | `pandoc` |
| Office | `soffice`, sometimes `libreoffice` |
| PDF | `pdfinfo`, `pdftoppm`, `pdftotext`, `qpdf`, `gs` or `gswin64c` |
| Ebooks | `ebook-convert` |
| Archives | `7z`, `7zz`, `tar` |
| 3D/CAD | `assimp`, `blender`, `FreeCADCmd` |
| Fonts | `fontforge` |
| GIS | `gdal_translate`, `ogr2ogr` |

Use the platform's command-discovery mechanism, such as `Get-Command` on PowerShell or `command -v` on POSIX shells.

## Installation policy

1. Prefer the tool's official distribution or the operating system's trusted package manager.
2. Show the exact package, source, license, disk impact, and why it is needed.
3. Obtain explicit authorization before installation.
4. Pin or record versions for automated and public services.
5. Re-run the capability probe after installation; package presence does not guarantee required codecs, delegates, filters, or export plugins.
6. Do not edit global security policies just to enable a format. Use a dedicated, sandboxed tool instead.

## Public conversion services

Run parsers and converters in isolated workers with CPU, memory, disk, process, network, and runtime limits. Use random working directories, disallow path traversal, scan inputs, disable macros and remote fetches, and delete temporary files according to a published retention policy. Keep original uploads private and require explicit consent before sending them to third-party APIs.
