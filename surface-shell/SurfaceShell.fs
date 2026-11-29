FeatureScript 3112;
import(path : "onshape/std/common.fs", version : "3112.0");

/*
 * Surface Shell (Southeast Expedition Medical)
 *
 * Works like Shell, but the result is a zero-thickness surface (sheet body) instead of a thin-walled solid.
 * Thicken the surface later to make the wall.
 *
 * How it works:
 *   1. The user selects faces to remove (openings) and/or whole parts (closed result), as in Shell.
 *   2. If the surface goes somewhere other than the original faces, the kept faces of the solid are offset with
 *      opOffsetFace (the same solid offset as Move Face > Offset). The removed faces do not move, so the
 *      surface boundary at each opening stays on the opening face, as the inner wall of a Shell does.
 *   3. The kept faces are extracted as a surface with opExtractSurface.
 *   4. The source solid is deleted (or kept as an identical copy if "Keep original part" is on).
 *
 * Sign convention: faces of a solid have outward normals. A positive opOffsetFace distance grows the solid.
 */

export enum SurfaceShellLocation
{
    annotation { "Name" : "Original faces" }
    ORIGINAL,
    annotation { "Name" : "Mid-wall" }
    MID,
    annotation { "Name" : "Opposite wall face" }
    OPPOSITE
}

export const SURFACE_SHELL_WALL_BOUNDS = { (inch) : [0, 0.08, 400], (millimeter) : [0, 2, 10000] } as LengthBoundSpec;

annotation { "Feature Type Name" : "Surface shell",
        "Feature Type Description" : "Shell a part into a zero-thickness surface at the original faces, the mid-wall, or the opposite wall face, ready to thicken." }
export const surfaceShell = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Faces to remove and parts to shell",
                    "Filter" : (EntityType.FACE && BodyType.SOLID && ConstructionObject.NO && SketchObject.NO && ModifiableEntityOnly.YES) ||
                        (EntityType.BODY && BodyType.SOLID && ModifiableEntityOnly.YES) }
        definition.entities is Query;

        annotation { "Name" : "Surface location" }
        definition.location is SurfaceShellLocation;

        annotation { "Name" : "Wall outward" }
        definition.isOutward is boolean;

        annotation { "Name" : "Create thickness variable", "Default" : false }
        definition.createVariable is boolean;

        if (definition.location != SurfaceShellLocation.ORIGINAL || definition.createVariable)
        {
            annotation { "Name" : "Wall thickness" }
            isLength(definition.wallThickness, SURFACE_SHELL_WALL_BOUNDS);
        }

        if (definition.createVariable)
        {
            annotation { "Name" : "Variable name", "Default" : "wallThickness" }
            definition.variableName is string;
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

        // Distance from the original faces to the surface, along the outward face normal.
        var offsetDistance = 0 * meter;
        if (definition.location == SurfaceShellLocation.MID)
        {
            offsetDistance = definition.wallThickness / 2;
        }
        else if (definition.location == SurfaceShellLocation.OPPOSITE)
        {
            offsetDistance = definition.wallThickness;
        }
        if (!definition.isOutward)
        {
            offsetDistance = -offsetDistance;
        }
        const needsOffset = abs(offsetDistance) > TOLERANCE.zeroLength * meter;

        // The source solid is modified by the offset, so a kept original is an identical copy made first.
        if (definition.keepOriginal && needsOffset)
        {
            opPattern(context, id + "keepCopy", {
                        "entities" : sourceBodies,
                        "transforms" : [identityTransform()],
                        "instanceNames" : ["original"]
                    });
        }

        const keepFaces = qSubtraction(qOwnedByBody(sourceBodies, EntityType.FACE), removeFaces);

        if (needsOffset)
        {
            try
            {
                opOffsetFace(context, id + "offset", {
                            "moveFaces" : keepFaces,
                            "offsetDistance" : offsetDistance
                        });
            }
            catch (error)
            {
                throw regenError("Could not offset the part faces. The wall may be thicker than a fillet radius or a feature of the part.", ["wallThickness"]);
            }
        }

        opExtractSurface(context, id + "surface", { "faces" : keepFaces });

        if (!definition.keepOriginal || needsOffset)
        {
            opDeleteBodies(context, id + "deleteSource", { "entities" : sourceBodies });
        }

        if (definition.createVariable)
        {
            setVariable(context, definition.variableName, definition.wallThickness);
        }
    });
