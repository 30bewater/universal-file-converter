# Archives and structured data

## Archive conversion

Treat archive conversion as extract-and-repack, not direct transcoding.

1. List members before extraction.
2. Reject absolute paths, drive-qualified paths, and parent traversal entries.
3. Extract into a newly created temporary directory, never the workspace root or a broad user directory.
4. Preserve originals and record encryption, permissions, timestamps, symbolic links, hard links, comments, and split volumes.
5. Repack only the verified extracted tree.
6. Test the target archive before reporting success.

Use literal paths and native argument arrays. Never build a command from archive member names. Do not extract untrusted executables automatically.

Typical inspection and validation:

```text
7z l INPUT
7z t OUTPUT
tar -tf INPUT
```

ZIP, 7z, RAR, tar, gzip, bzip2, xz, and zstd have different feature models. A conversion may lose ownership, executable bits, links, encryption, recovery records, comments, or timestamps.

## CSV, TSV, JSON, JSONL, and NDJSON

Use the bundled converter for ordinary tabular object records:

```text
python scripts/convert_structured.py INPUT.json OUTPUT.csv
python scripts/verify_output.py OUTPUT.csv
```

The script refuses overwrite by default and writes atomically. It accepts a JSON object, an array of objects, or one object per JSON line. Nested values written to CSV/TSV become compact JSON strings. CSV/TSV values are text, so scalar types may not round-trip.

Before conversion, determine encoding, delimiter, quoting, header presence, newline convention, null representation, duplicate columns, row shape, and required schema. For large inputs, use a streaming data engine rather than loading the entire dataset.

## Spreadsheets and columnar data

- Use LibreOffice for XLS/XLSX/ODS to CSV when the workbook is ordinary and macro execution is disabled.
- Export one sheet at a time and name the selected sheet; CSV cannot preserve formulas, formatting, charts, comments, merged cells, or multiple sheets.
- Use a Python data stack, DuckDB, or Arrow tools for Parquet/Arrow conversions after checking schema, timestamps, decimals, nested columns, and compression.
- Use database-native export for SQLite and other databases. Do not interpret an arbitrary database as one flat table.

## Validation

Compare row counts, field names, null counts, representative values, numeric precision, dates/time zones, encodings, and schema. For archives, run an integrity test and compare the member inventory.
