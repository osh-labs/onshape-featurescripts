# Surface Shell

Shell-like feature that produces a zero-thickness surface (sheet body) instead of a thin-walled solid. Thicken it
later with the standard Thicken feature.

## Inputs

| Parameter | Purpose |
|---|---|
| Faces to remove and parts to shell | Faces to leave open (as in Shell), or whole parts for a closed surface. |
| Surface location | Which face of the future wall the surface represents: Original faces, Mid-wall, or Opposite wall face. |
| Wall outward | Off: the wall is inside the part (Shell default). On: the wall is outside (Shell outward). |
| Wall thickness | Planned wall thickness. Shown when the location is not Original faces, or a variable is created. |
| Create thickness variable / Variable name | Stores the wall thickness as a Part Studio variable (default `#wallThickness`) for use in Thicken. |
| Keep original part | Keeps the solid. When an offset is applied, the kept part is an identical copy (new part identity). |

## Method

1. Kept faces (all faces of the part minus the removed faces) are offset with `opOffsetFace` by 0, t/2, or t,
   inward or outward. Removed faces do not move, so the surface edge at each opening stays on the opening face,
   matching the inner wall of a Shell.
2. Kept faces are extracted as a surface with `opExtractSurface`.
3. The source solid is deleted unless Keep original part is on.

## Thickening afterwards

Extracted surface normals are expected to follow the solid's outward face normals (not yet verified in Onshape).

| Location | Wall inward (default) | Wall outward |
|---|---|---|
| Original faces | Thicken t, flipped (toward the inside) | Thicken t, along the normal |
| Mid-wall | Thicken t/2 both directions | Thicken t/2 both directions |
| Opposite wall face | Thicken t, along the normal | Thicken t, flipped |

## Limits

- Same as Shell: an inward wall thicker than the smallest concave fillet radius (or an outward wall versus a convex
  fillet), or thicker than a thin region of the part, fails the offset.
- With Original faces and no variable, no thickness is needed, so the field is hidden.

## Status

Written offline against FeatureScript 3112. Not yet compiled or regenerated in Onshape.
