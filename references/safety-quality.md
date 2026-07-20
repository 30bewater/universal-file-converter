# Safety and quality controls

Apply this reference for untrusted inputs, public upload services, recursive batches, high-value originals, encrypted content, secrets, or fidelity-sensitive conversions.

## Filesystem safety

- Resolve the exact source and destination before execution.
- Reject input/output identity unless the user explicitly authorizes in-place work.
- Default to a new output filename and refuse existing outputs.
- Avoid broad globs for destructive or recursive operations. Enumerate and validate exact files first.
- Extract archives only into a new, validated temporary directory.
- Preserve the source until every output passes validation and the user has accepted the result.

## Command safety

- Pass arguments as an array where possible. Otherwise quote literal paths for the active shell.
- Never use `eval`, interpolate archive member names, or execute commands embedded in metadata.
- Keep passwords, stream keys, signed URLs, and API tokens out of command lines, logs, and reports.
- Set time, memory, pixel, page, frame, recursion, decompression, and output-size limits for untrusted files.
- Do not disable ImageMagick policy rules, Office macro protection, PDF sandboxing, or antivirus controls to complete a conversion.

## Conversion semantics

Classify the operation before execution:

- **Lossless container change:** payload can remain byte-equivalent, subject to target compatibility.
- **Lossless re-encoding:** content representation changes without intended information loss, though metadata may still change.
- **Lossy encoding:** quality or information is discarded.
- **Rendering:** editable structure becomes appearance.
- **Extraction:** only a subset such as text, audio, frames, or one sheet is retained.
- **Reconstruction:** structure is inferred from rendered or flattened content, as with PDF-to-DOCX.
- **Repacking:** archive contents are extracted and stored under another archive feature model.

Tell the user which class applies.

## Metadata and privacy

Ask whether to preserve, normalize, or remove EXIF, GPS, author, comments, revision history, hidden sheets, embedded files, thumbnails, chapters, subtitles, and document properties. Treat metadata stripping as irreversible.

## Quality validation

Use more than existence checks when the output matters:

- Media: decodeability, duration, streams, dimensions, sample rate, channel layout, subtitles, sync.
- Images: dimensions, frames, alpha, bit depth, colorspace, ICC profile, orientation, rendered sample.
- Documents: page/slide/sheet counts, fonts, formulas, links, notes, images, headings, reading order.
- Data: schema, rows, nulls, precision, dates/time zones, encoding, delimiters.
- Archives: integrity, inventory, paths, permissions, links, encryption.
- 3D/CAD/GIS/fonts: units, coordinate systems, geometry, materials, glyph coverage, tables, licenses.

For batches, produce a machine-readable manifest with source, output, tool version, command or options, start/end time, exit status, validation result, and warning summary.

## Boundaries

Do not bypass DRM, access controls, passwords, digital signatures, proprietary encryption, or licensing restrictions. A damaged or unsupported file may require the originating application. State that limitation rather than fabricating a route.
