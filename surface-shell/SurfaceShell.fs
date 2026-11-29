FeatureScript 3112;
import(path : "onshape/std/common.fs", version : "3112.0");
// Icon: upload surfaceShell-icon.svg to this document, then replace the element id and version below
// (Onshape fills both in when you insert the import from the toolbar) and uncomment this line and the
// "Icon" entry in the feature annotation.
// icon::import(path : "ICON_ELEMENT_ID", version : "ICON_VERSION_ID");

/*
 * Surface Shell FS (Southeast Expedition Medical)
 *
 * Works like Shell, but the result is zero-thickness surfaces (sheet bodies) instead of a thin-walled solid.
 * Thicken a surface later to make the wall.
 *
 * Modes:
 *   Original faces       one surface on the kept faces of the part.
 *   With wall thickness  surfaces on the inner face, the outer face, or both faces of a wall of the given
 *                        thickness: inside the part (default), outside it (direction button), or centred on
 *                        the original faces (Symmetric).
 *
 * Method:
 *   1. Kept faces = every face of each part minus the faces selected for removal (openings).
 *   2. For each requested surface, the kept faces are offset with opOffsetFace (a solid offset, as Move face >
 *      Offset) to the surface's position, then extracted with opExtractSurface. The outer surface is made first;
 *      the inner one is reached by a second offset from there. Removed faces never move, so the surface edge at
 *      each opening stays on the opening face, as the walls of a Shell do.
 *   3. The source solid is deleted, or kept as an identical copy made before any offset.
 *
 * Sign convention: faces of a solid have outward normals; a positive opOffsetFace distance grows the solid.
 */

export enum SurfaceShellMode
{
    annotation { "Name" : "Original faces" }
    ORIGINAL,
    annotation { "Name" : "With wall thickness" }
    THICKNESS
}

export enum SurfaceShellOutput
{
    annotation { "Name" : "Inner and outer" }
    BOTH,
    annotation { "Name" : "Inner only" }
    INNER,
    annotation { "Name" : "Outer only" }
    OUTER
}

export const SURFACE_SHELL_WALL_BOUNDS = { (inch) : [0, 0.08, 400], (millimeter) : 2 } as LengthBoundSpec;

annotation { "Feature Type Name" : "Surface Shell FS",
        // "Icon" : icon::BLOB_DATA,
        "Feature Type Description" : "Shells a part into zero-thickness surfaces instead of a thin solid, ready to thicken later. 1. Select the faces to leave open, or a whole part for a closed surface. 2. Choose Original faces for one surface on the part's faces, or With wall thickness to place surfaces on the inner face, the outer face, or both faces of a wall. 3. Set the thickness, and the direction (inside or outside the part) or Symmetric. 4. Thicken the surface afterwards.",
        "Tooltip" : "Shell a part into zero-thickness surfaces for thickening later" }
export const surfaceShell = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Faces to remove and parts to shell",
                    "Filter" : (EntityType.FACE && BodyType.SOLID && ConstructionObject.NO && SketchObject.NO && ModifiableEntityOnly.YES) ||
                        (EntityType.BODY && BodyType.SOLID && ModifiableEntityOnly.YES) }
        definition.entities is Query;

        annotation { "Name" : "Surface" }
        definition.mode is SurfaceShellMode;

        if (definition.mode == SurfaceShellMode.THICKNESS)
        {
            annotation { "Name" : "Symmetric", "Default" : false }
            definition.symmetric is boolean;

            annotation { "Name" : "Wall thickness" }
            isLength(definition.wallThickness, SURFACE_SHELL_WALL_BOUNDS);

            if (!definition.symmetric)
            {
                annotation { "Name" : "Wall outside the part", "UIHint" : UIHint.OPPOSITE_DIRECTION }
                definition.outward is boolean;
            }

            annotation { "Name" : "Surfaces to create" }
            definition.output is SurfaceShellOutput;

            annotation { "Name" : "Create thickness variable", "Default" : false }
            definition.createVariable is boolean;

            if (definition.createVariable)
            {
                annotation { "Name" : "Variable name", "Default" : "wallThickness" }
                definition.variableName is string;
            }
        }

        annotation { "Name" : "Keep original part", "Default" : false }
        definition.keepOriginal is boolean;
    }
    {
        const removeFaces = qEntityFilter(definition.entities, EntityType.FACE);
        const wholeParts = qEntityFilter(definition.entities, EntityType.BODY);
        const sourceBodies = qUnion([qOwnerBody(removeFaces), wholeParts]);

        if (isQueryEmpty(context, sourceBodies))
        {
            throw regenError("Select faces to remove, or parts to convert to a closed surface.", ["entities"]);
        }

        for (var sourceBody in evaluateQuery(context, sourceBodies))
        {
            if (isQueryEmpty(context, qSubtraction(qOwnedByBody(sourceBody, EntityType.FACE), removeFaces)))
            {
                throw regenError("Every face of a part is selected for removal. Leave at least one face.", ["entities"], removeFaces);
            }
        }

        // Surface positions, as offsets of the kept faces along their outward normals, outer surface first.
        var names = ["surface"];
        var offsets = [0 * meter];
        if (definition.mode == SurfaceShellMode.THICKNESS)
        {
            const t = definition.wallThickness;
            var outerOffset = 0 * meter;
            if (definition.symmetric)
            {
                outerOffset = t / 2;
            }
            else if (definition.outward)
            {
                outerOffset = t;
            }
            const innerOffset = outerOffset - t;

            names = [];
            offsets = [];
            if (definition.output != SurfaceShellOutput.INNER)
            {
                names = append(names, "outer");
                offsets = append(offsets, outerOffset);
            }
            if (definition.output != SurfaceShellOutput.OUTER)
            {
                names = append(names, "inner");
                offsets = append(offsets, innerOffset);
            }
        }

        var needsOffset = false;
        for (var k = 0; k < size(offsets); k += 1)
        {
            if (abs(offsets[k]) > TOLERANCE.zeroLength * meter)
            {
                needsOffset = true;
            }
        }

        // The source solid is modified by the offsets, so a kept original is an identical copy made first.
        if (definition.keepOriginal && needsOffset)
        {
            opPattern(context, id + "keepCopy", {
                        "entities" : sourceBodies,
                        "transforms" : [identityTransform()],
                        "instanceNames" : ["original"]
                    });
        }

        const keepFaces = qSubtraction(qOwnedByBody(sourceBodies, EntityType.FACE), removeFaces);

        var currentOffset = 0 * meter;
        for (var k = 0; k < size(offsets); k += 1)
        {
            const step = offsets[k] - currentOffset;
            if (abs(step) > TOLERANCE.zeroLength * meter)
            {
                opOffsetFace(context, id + (names[k] ~ "Offset"), {
                            "moveFaces" : keepFaces,
                            "offsetDistance" : step
                        });
                currentOffset = offsets[k];
            }
            opExtractSurface(context, id + names[k], { "faces" : keepFaces });
        }

        if (!definition.keepOriginal || needsOffset)
        {
            opDeleteBodies(context, id + "deleteSource", { "entities" : sourceBodies });
        }

        if (definition.mode == SurfaceShellMode.THICKNESS && definition.createVariable)
        {
            setVariable(context, definition.variableName, definition.wallThickness);
        }
    });
