# Surface Shell FS

Shell-like Onshape custom feature that produces zero-thickness surfaces (sheet bodies) instead of a thin-walled
solid. Thicken a surface later with the standard Thicken feature.

| File | Purpose |
|---|---|
| `SurfaceShell.fs` | Feature Studio source (FeatureScript 3112) |
| `surfaceShell-icon.svg` | Toolbar icon (24 x 24) |
| `SurfaceShell_User_Guide.pdf` | User guide |
| `tools/build_user_guide.py` | Rebuilds the guide (ReportLab): `python3 surface-shell/tools/build_user_guide.py` |

## Inputs

| Parameter | Purpose |
|---|---|
| Faces to remove and parts to shell | Faces to leave open (as in Shell), or whole parts for a closed surface. |
| Surface | Original faces (one surface on the kept faces), or With wall thickness. |
| Symmetric | Thickness mode. Wall centred on the part's faces (t/2 each side); hides the direction button. |
| Wall thickness | Thickness mode. Wall thickness t. |
| Direction button | Thickness mode, not symmetric. Default: wall inside the part. Flipped: wall outside. |
| Surfaces to create | Thickness mode. Inner and outer (default), Inner only, Outer only. |
| Create thickness variable / Variable name | Thickness mode. Stores t as a Part Studio variable (default `#wallThickness`). |
| Keep original part | Keeps the solid. When an offset is needed, the kept part is an identical copy (new part identity). |

## Surface positions (offset of the kept faces along the outward normal)

| Wall placement | Outer surface | Inner surface |
|---|---|---|
| Inside (default) | 0 | -t |
| Outside | +t | 0 |
| Symmetric | +t/2 | -t/2 |

## Method

1. Kept faces = all faces of the part minus the removed faces.
2. For each requested surface, outer first: offset the kept faces with `opOffsetFace` to the surface position (the
   inner surface is reached by a second offset from the outer position), then extract them with
   `opExtractSurface`. Removed faces never move, so surface edges at openings stay on the opening faces.
3. Delete the source solid, unless Keep original part is on.

## Icon

Upload `surfaceShell-icon.svg` to the Onshape document as a blob element, then in `SurfaceShell.fs` replace the
commented `icon::import(...)` line with the import Onshape generates and uncomment the `"Icon"` annotation entry.

## Limits

- Same as Shell: an inner surface deeper than a convex fillet radius, an outer surface beyond a concave fillet
  radius, or any offset wider than a thin region fails.
- Cumulative offsets: if the outward offset removes a small face, the inner surface (made from that state) lacks
  it too. Use Inner only in that case.

## Status

The first version (Original faces / Mid-wall / Opposite wall face) was tested in Onshape. The current dialog
(Original faces / With wall thickness) has not yet been compiled in Onshape.
