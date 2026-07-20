# Raster images and vector graphics

Use ImageMagick for raster transformations and Inkscape for vector-aware import/export. Query local support with `magick identify -list format`; many formats require delegates not present in every build.

## Raster workflow

1. Inspect dimensions, frames, colorspace, bit depth, alpha, orientation, profiles, and metadata.
2. Decide whether the target supports alpha, animation, HDR, CMYK, layers, and embedded profiles.
3. Preserve color profiles unless the user requests stripping or a known target requires conversion.
4. Flatten transparency onto an explicit background before JPEG output.
5. Write a new file. Avoid `mogrify` because it is designed for batch and in-place operations.

```text
magick identify -verbose INPUT
magick INPUT.png -background white -alpha remove -alpha off -quality 88 OUTPUT.jpg
magick INPUT.tif -auto-orient -resize "1920x1920>" OUTPUT.webp
```

Quote geometry strings because `>`, `<`, and `^` are shell-sensitive.

## Vector workflow

Prefer Inkscape for SVG, PDF, EPS, PS, EMF, and WMF routes when vector fidelity matters:

```text
inkscape INPUT.svg --export-filename=OUTPUT.pdf
inkscape INPUT.svg --export-type=png --export-filename=OUTPUT.png --export-dpi=144
```

Warn when filters, fonts, clipping, transparency, text, or unsupported effects may be rasterized or converted to paths. PDF-to-SVG conversion is not guaranteed to recover the original editable structure.

## Security

Treat public uploads as untrusted. Enforce input-size, pixel-count, frame-count, memory, disk, and runtime limits. Do not weaken ImageMagick `policy.xml` to make a conversion work; choose a dedicated tool or sandbox instead. Avoid remote URL coders and indirect reads for untrusted inputs.

## Validation

Use `magick identify OUTPUT`, compare dimensions and frames, check alpha and colorspace, and render a representative preview. Parse SVG as XML and, when possible, render it to confirm external resources and fonts resolve.
