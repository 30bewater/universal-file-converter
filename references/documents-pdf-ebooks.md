# Documents, Office, PDF, and ebooks

Choose between semantic conversion and visual rendering. No generic converter guarantees perfect layout, fonts, tracked changes, formulas, macros, animations, annotations, accessibility tags, or pagination.

## Pandoc: semantic documents

Use Pandoc for Markdown, HTML, reStructuredText, LaTeX, Org, AsciiDoc, DOCX, ODT, EPUB, and related semantic formats. Confirm actual formats with:

```text
pandoc --list-input-formats
pandoc --list-output-formats
```

```text
pandoc INPUT.md --standalone --output OUTPUT.docx
pandoc INPUT.docx --to=gfm --output OUTPUT.md
```

Use a reference document when styles matter. Treat PDF output as a rendering pipeline that may require a separate PDF engine.

## LibreOffice: Office layout conversion

Use LibreOffice headlessly for Office-to-Office and Office-to-PDF conversions. Use a fresh temporary user profile for automation to avoid conflicts with an open GUI instance.

```text
soffice --headless --convert-to pdf --outdir OUTPUT_DIR INPUT.docx
```

Select explicit filters for ambiguous formats. Never enable or execute macros. Inspect formulas, charts, comments, hidden sheets, notes, transitions, and fonts after conversion.

## PDF

- Inspect with `pdfinfo` and validate with `qpdf --check`.
- Render pages with Poppler (`pdftoppm`) when images are the intended result.
- Extract plain text with `pdftotext`; do not describe that as editable-document recovery.
- Use OCRmyPDF only for scanned PDFs and only when OCR is requested or necessary.
- Use qpdf for structural transformations such as page selection, linearization, encryption handling with authorized credentials, and repair.
- Avoid routing PDF through ImageMagick on public inputs or by weakening policy settings.

PDF-to-DOCX is a reconstruction task, not a reversible format conversion. Disclose likely layout and reading-order changes and prefer a specialist extractor when fidelity matters.

## Ebooks

Use Calibre `ebook-convert` for MOBI, AZW3, EPUB, FB2, and related ebook formats. Use Pandoc for EPUB and markup-oriented conversions. Do not remove DRM. Preserve or explicitly replace title, author, language, cover, table of contents, and navigation metadata.

## Validation

Validate ZIP-based containers (`docx`, `xlsx`, `pptx`, `odt`, `ods`, `odp`, `epub`), then open or render representative pages. Compare page/slide/sheet counts and inspect fonts, formulas, images, links, footnotes, and navigation.
