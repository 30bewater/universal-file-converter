# Specialist formats

Use these routes only when a specialist engine is installed and the user understands domain-specific loss. Prefer an application-native exporter for proprietary formats.

## 3D assets

Use Assimp for straightforward mesh interchange and Blender headlessly for scene-aware conversion. Inspect units, axes, transforms, hierarchy, materials, textures, UVs, normals, animation, cameras, lights, shape keys, and external references.

- Common interchange: glTF/GLB for real-time delivery, OBJ for simple static meshes, STL for geometry-only fabrication, FBX where a supported ecosystem requires it.
- Never imply that STL preserves materials or scene hierarchy.
- Package external textures or convert to GLB when a self-contained result is required.
- Render a thumbnail and compare bounding boxes, material count, mesh count, and animation range.

## CAD

Use FreeCADCmd for supported STEP, IGES, BREP, STL, and DXF workflows. DWG often requires a vendor or ODA-compatible converter. Confirm units, coordinate system, solids versus meshes, layers, blocks, constraints, tolerances, and drawings.

Do not claim a mesh export is an editable solid-model conversion. Validate geometry and units in a CAD viewer.

## Fonts

Use FontForge or fonttools for supported transformations. Check glyph coverage, Unicode maps, OpenType tables, hinting, variable axes, kerning, color glyphs, licensing, and embedding restrictions.

WOFF/WOFF2 conversion is usually web packaging; it does not grant redistribution rights. Do not modify or redistribute a font whose license forbids it.

## Geospatial data

Use GDAL for raster conversion and OGR for vector datasets. Inspect coordinate reference system, axis order, datum, units, geotransform, nodata, bands, data types, geometry validity, fields, encoding, and sidecar files.

- `gdalinfo --formats` and `ogrinfo --formats` report local capabilities.
- A Shapefile is a multi-file dataset; copy every required sidecar.
- Reprojection is a spatial transformation, not a simple container conversion. State the target CRS explicitly.
- Validate bounds, feature count, CRS, nodata, and representative geometry.

## Other proprietary or scientific formats

Search for an official, format-native CLI or documented SDK. Prefer reversible export and preserve the source. If support requires an online service, disclose upload, privacy, cost, file-size, and retention implications before use. Never upload user files without authorization.
