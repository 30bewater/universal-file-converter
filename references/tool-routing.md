# Tool routing and capability discovery

Choose by source content, target representation, and fidelity goal. Treat the table as a preference order, not proof that a local build supports every listed format.

| Need | Preferred tool | Useful capability check | Common fallback |
|---|---|---|---|
| Video/audio inspect | FFprobe | `ffprobe -show_format -show_streams -of json INPUT` | MediaInfo |
| Video/audio convert | FFmpeg | `ffmpeg -demuxers`, `-muxers`, `-encoders`, `-decoders` | GStreamer |
| Raster image | ImageMagick | `magick identify -list format` | GraphicsMagick, libvips |
| SVG/vector export | Inkscape | `inkscape --version` | ImageMagick for raster-only results |
| Markup/document semantics | Pandoc | `pandoc --list-input-formats` and `--list-output-formats` | LibreOffice |
| Office layout conversion | LibreOffice | `soffice --version` | Native Office automation when authorized |
| PDF inspect/repair | Poppler + qpdf | `pdfinfo INPUT`, `qpdf --check INPUT` | Ghostscript for controlled rendering |
| Ebook | Calibre | `ebook-convert --version` | Pandoc for EPUB/markup routes |
| Archive | 7-Zip or tar | `7z i`, `tar --version` | Platform ZIP support |
| CSV/TSV/JSON/JSONL | Bundled Python script | Run a dry conversion and validator | Python data stack |
| 3D | Assimp or Blender | `assimp listext`, `blender --version` | Application-native exporter |
| CAD | FreeCADCmd | `FreeCADCmd --version` | Vendor tool or ODA converter |
| Fonts | FontForge | `fontforge --version` | fonttools for supported transformations |
| Raster/vector GIS | GDAL/OGR | `gdalinfo --formats`, `ogrinfo --formats` | QGIS processing tools |

## Route selection

1. Prefer a native container-preserving operation when the user only needs remuxing or repackaging.
2. Prefer a semantic document converter when editable structure matters; prefer a renderer when visual appearance matters.
3. Prefer a specialist vector, CAD, 3D, font, or GIS engine over a generic image/document converter.
4. Prefer a single conversion step. If an intermediate is unavoidable, use a lossless, well-supported intermediate and explain it.
5. Detect local capabilities immediately before execution; codec and delegate support differs across builds.
6. Reject routes that require executing macros, embedded scripts, or untrusted plugins.

## Unsupported route behavior

Do not improvise a destructive chain. Report the detected source and target, missing engine or delegate, likely fidelity risk, and one or two safe options. Ask the user to choose when alternatives have materially different output semantics.
