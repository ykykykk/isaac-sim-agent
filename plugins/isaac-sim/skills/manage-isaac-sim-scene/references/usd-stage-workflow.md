# USD stage and composition workflow

Validation, reference traversal, reopening, and composed-stage proof in this reference are explicit-check mode only. Default edits use only the smallest target, format, relationship, save, or destructive-risk check.

## Identify the authored target

Before editing, record:

- stage root layer, session layer, current edit target, and layer stack;
- `defaultPrim`, up axis, metres per unit, time codes, and frame rate;
- target prim existence, type, active/load/instance state, transforms, variants, and applied schemas;
- sublayers, references, payloads, inherits, specializes, relocates, and unresolved asset paths;
- whether the requested change belongs in an override/sublayer instead of a large source layer.

Do not infer that a payload failure is a missing file. Inspect the referenced layer's `defaultPrim` and test whether the composition arc expects an empty prim path or an explicit prim path. An existing file with the wrong target prim still composes incorrectly.

## Preserve USD invariants

- Keep relative asset and texture paths portable relative to the layer that authors them.
- Preserve units, up axis, time codes, prim paths, transforms, variants, material bindings, instance relationships, and layer strength unless the request changes them.
- Prefer a small override or sublayer over rewriting a large composed stage.
- Treat `.usd` as binary until its header proves text; edit `.usda` as text only after confirming encoding, and never patch USDC bytes.
- Check every hard-coded prim path against the live stage before mutation.
- Do not silently flatten composition, break instancing, replace unavailable schemas, or retarget a prim merely to make an error disappear.

## Validate composition

After editing, reopen or reload the affected layer when appropriate, read the same prim and layer-stack facts back, inspect unresolved paths and console warnings, and run `usdchecker` plus reference-existence checks when tools are available. For a payload or reference, prove that the composed prim exists and contains the expected payload geometry or attributes; successful layer creation alone is insufficient.
