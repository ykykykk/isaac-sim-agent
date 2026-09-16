# Isaac Sim materials and lighting

Material/light read-back, asset traversal, viewport screenshots, and render comparison in this reference are explicit-check mode only. In default edit mode, make the requested change and leave visual acceptance to the user.

## Materials and textures

1. Inspect the bound material, shader implementation, inputs, texture asset paths, color space, UV primvar, tangent/normal conventions, and inherited or collection bindings.
2. Resolve texture paths relative to the authoring layer, not the process working directory.
3. Modify the narrowest compatible shader or binding. Do not silently substitute OmniPBR, MDL, MaterialX, or USD Preview when the requested implementation is unavailable.
4. For normal maps, verify the source convention, tangent basis, UV orientation, scale, and any V-flip control in the actual shader. Do not assume a flip from filename or DCC origin alone.
5. Read the material binding and shader values back, inspect console warnings, and verify appearance from the intended camera and lighting.

## Lights

- Inspect the active light prims, types, transforms, exposure/intensity, color or temperature, shaping, visibility, and renderer-specific attributes before editing.
- Keep light roots and prim paths project-defined. Add an override at the correct layer strength rather than duplicating a light that is already composed.
- For random lighting, require an explicit seed and return or record realized parameters.
- Verify the stage values and a viewport/render result. A created light prim that does not illuminate the composed scene is not complete.

## Reporting

Report the authored layer, material or light prim, binding target, changed inputs, path portability, console state, render/viewport evidence, and any renderer or shader feature that could not be validated.
