# Isaac Sim scripting and validation

All validation ladders, console review, reruns, USD checks, screenshots, renders, and persistence proof in this reference are explicit-check mode only unless the smallest check is required to prevent destructive, data-loss, serious configuration, or security risk.

## Host execution

- Run scripts importing `omni.*`, `carb`, or Isaac extensions inside the connected Isaac Sim process or its supported runtime, not stock Python.
- Keep edits narrow and idempotent. Accept the stage, root paths, parameters, and seed as explicit inputs rather than embedding one project's absolute paths.
- Before mutation, return stage identity and prove every target prim exists. Refuse broad wildcard edits when the requested targets can be enumerated.
- Keep randomization deterministic with an explicit seed and report realized values.
- Avoid saving from a helper until the same script or a follow-up probe has read back the requested attributes and the console is clean of new relevant errors.
- Probe the connected Isaac Sim version for the semantic API actually available. Do not assume a guide's `pxr.Semantics` symbol exists when the installed Isaac utilities expose the supported authoring helper elsewhere.

## Validation levels

Distinguish these claims:

1. Static source check: syntax and import ownership are valid, but no Isaac runtime behavior was tested.
2. Live execution: code ran in Isaac Sim and returned without exception.
3. Stage read-back: target prims, attributes, bindings, and composition match the request.
4. USD validation: `usdchecker` and referenced-path checks pass where available.
5. Visual validation: viewport or render confirms camera, scale, axes, geometry, materials, and lighting.
6. Persistence: the intended layer or derived stage was saved and can be reopened with the same result.
7. Consumer validation: the downstream consumer, such as Replicator or Ground Truth, resolves the intended semantic objects without duplicate wrapper/payload identities.

Do not collapse these into one success statement. Report the highest level actually proven and list missing levels.
