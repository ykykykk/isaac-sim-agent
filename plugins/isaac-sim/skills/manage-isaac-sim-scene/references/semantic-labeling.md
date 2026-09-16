# USD semantic labeling workflow

Semantic read-back, Replicator queries, Ground Truth proof, screenshots, and full consistency checks in this reference run only when the user explicitly requests checking. Default edits stop after the requested authoring operation and the smallest necessary safety check.

## Keep the taxonomy project-local

Read the consuming project's project-local taxonomy contract before authoring labels. That contract owns the exact taxonomy names, label vocabulary, file/path mapping, exclusions, and inference rules. This Agent owns only the reusable workflow and must not import one project's labels into another project.

Use filenames as evidence only when the project contract defines an anchored, exhaustive pattern. Classify every production USD as planned, explicitly skipped, or an error; a near match must fail closed instead of receiving a guessed label. Keep per-frame state, action results, and other runtime annotations out of stable source-asset labels unless the project contract explicitly makes them persistent metadata.

## Derive labels from visual evidence

Use this route when exported object roots have opaque DCC names or when filenames do not establish object meaning.

1. Capture at least one overview and representative close views from the connected user-visible viewport. When temporarily framing prims, snapshot the live camera state, wait for viewport frames before capture, and restore the camera or leave an explicitly useful agreed overview.
2. Pair the images with an inventory of candidate object-root Xforms, world-space bounds, bound materials, mesh counts, and repeating spatial arrangements. Names such as `Text004_003` or `Box001_065` are identifiers, not semantic evidence.
3. Build a project-local evidence table from visible object identity to exact Prim path. Repeated units should be mapped by stable spatial pairing, visible identifiers, size, and material together; one cue alone is insufficient.
4. Separate direct observations from inference. Visible color and readable text may use orthogonal project taxonomies such as color, identifier, or display text. Do not infer hidden contents, material type, or operational purpose from color alone.
5. Put labels on the countable Xform object roots and avoid repeating them on Mesh children. When a support item is a separate sibling object, classify it independently; use `part` only when the component is structurally owned by a labeled parent.
6. If the corrected asset is sublayered or referenced by a stronger layer, inspect that layer for stale root labels. Synchronize only the classification it actually overrides; keep the detailed object map in the semantic source layer.

Viewport file capture can be asynchronous. In Isaac Sim builds where `capture_viewport_to_file` returns a `MultiAOVFileCapture`, wait through its `wait_for_result()` method rather than awaiting the capture object itself. This is an execution detail to probe in the connected version, not a project taxonomy rule.

## Choose one semantic object root

- Put the object's primary `class` on the prim that represents one countable semantic object in the composed stage.
- Do not repeat the same `class` on both a wrapper and its referenced or payload root. Inherited labels can make one physical object appear twice to consumers.
- Use a component taxonomy such as `part` for wheels, buckets, stones, or other subcomponents when a second `class` would override or duplicate the parent object's identity.
- Keep orthogonal facts in separate project-owned taxonomies, for example hierarchy, material kind, generation stage, or source shape. Taxonomy names and allowed values still come from the project contract.
- Inspect applied schemas and authored labels on the wrapper, payload/reference root, instance/prototype boundary, and representative descendants before choosing the authoring prim.

## Author safely in the connected host

1. Confirm the user-visible stage, then inventory the exact production scope, exclusions, file sizes, timestamps, dependencies, and current label state.
2. Produce a dry-run manifest with one explicit rule for every target file and prim. Record pre-change hashes and make a verified recoverable backup before broad writes.
3. Probe the connected Isaac Sim version for its supported semantic authoring API. Prefer the installed Isaac utility that accepts a `Usd.Prim`; do not assume a documentation example's `pxr.Semantics` symbol is present.
4. Author only taxonomies owned by the project contract. Preserve unrelated schemas, labels, metadata, composition arcs, transforms, variants, materials, and instancing.
5. Make the operation idempotent. Replacing a taxonomy means comparing the current and desired values first. If an owned taxonomy is intentionally cleared, verify whether the helper left an empty attribute or applied schema; remove that empty owned property/schema only when the project contract authorizes removal and the pre-state is recoverable.
6. Save and reopen every changed layer through USD/Isaac APIs. Never patch `.usdc` bytes or assume `.usd` is text.
7. Reopen known stronger sublayers, references, or wrappers that can override the changed root and verify their composed labels remain consistent.

## Prove the result at three boundaries

### Authored layers

Reopen every targeted file and compare exact prim paths, taxonomy values, documentation, hashes, and relative references with the manifest. Run the batch twice; the second apply must report zero changes.

### Composed stage and consumer query

Restore the intended entry stage, inspect representative composed prims, and query semantics through the actual downstream API. For Replicator, inspect the concrete prim output rather than treating query construction as a result. Count returned object roots and check for wrapper/payload duplicates, inherited component labels, and class overrides.

### Clean up verification-created runtime objects

Replicator semantic queries can create a runtime OmniGraph such as `/Replicator/SDGPipeline`, with nodes such as `OgnGetPrims` and `OnImpulseEvent`. Query success does not remove that graph automatically.

1. Before verification, record whether `/Replicator`, render products, annotators, writers, temporary cameras, or similarly named runtime objects already exist. Track the exact paths or handles created by the current verification.
2. Preserve the required query, visual, or annotator evidence first. Stop or release any current consumers before cleanup.
3. After verification, cleanup is allowed and normally preferred for objects created only by the current verification. Remove only those newly created paths or handles; never remove a pre-existing or user-owned Replicator graph, writer, annotator, render product, camera, or pipeline.
4. If the user asks to keep the current runtime state, do not clean it up. Do not save a transient validation graph into a source asset merely to preserve verification state.
5. After cleanup, recheck the stage tree, active stage identity, semantic query target labels, console state, and source-asset hash or persistence state. A successful removal call alone is not proof that the asset and visible session were preserved.

Prefer a session layer or temporary verification stage when the connected Isaac Sim version supports it. If a transient graph is authored into the asset edit target, remove it before saving and prove that only the intended semantic edits persist.

### Visual or annotator proof

When the requested outcome is semantic segmentation, instance segmentation, or bounding boxes, inspect the corresponding Ground Truth/annotator output or visualization. A clean layer read-back or Replicator path query does not by itself prove rendered annotation correctness.

Run `usdchecker` or `UsdUtils.ComplianceChecker`, reference-existence checks, and console review after mutation. Compare any compliance findings with the pre-change baseline so pre-existing material or exporter issues are not misreported as labeling regressions. Restore the user's original stage when batch verification opened other assets, and report which of authored, composed, consumer, visual, and persistence boundaries were actually proven.
