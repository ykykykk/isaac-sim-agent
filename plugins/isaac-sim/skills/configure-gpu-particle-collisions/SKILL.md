---
name: configure-gpu-particle-collisions
description: Diagnose and configure Isaac Sim GPU PhysX particle contact with floors, bins, buckets, wheels, and vehicle colliders. Use when particles tunnel, explode, ignore a collider, or collide with unintended vehicle parts.
---

# Configure GPU particle collisions

Inspect the actual collision prims and their asset-owning USD layer, not just the parent object or its visible mesh. Confirm PhysX GPU dynamics/broadphase, particle-system `nonParticleCollisionEnabled`, collision API/approximation, and any `CollisionGroup` or `FilteredPairsAPI` filters. Visibility does not disable a collider. Put persistent vehicle-shape fixes in the vehicle asset layer; put scene-specific interaction filters in the consuming scene.

Prefer primitive shapes for broad simple regions and low-vertex convex hulls where a bucket edge or side plate needs a closer fit. Do not assume that authoring `convexHull` guarantees GPU contact: a long/thin cooked convex can become CPU-only and then fail to contact GPU particles. Check the cooking warning and the [Omni Physics collider compatibility guide](https://docs.omniverse.nvidia.com/kit/docs/omni_physics/110.1/dev_guide/rigid_bodies_articulations/rigid_bodies.html) for the installed version. Static triangle meshes, dynamic meshes, cylinders, and convex decomposition have different compatibility and cost; choose by actual rigid-body role and contact geometry, not one blanket rule. The [collider guide](https://docs.omniverse.nvidia.com/kit/docs/omni_physics/110.0/dev_guide/rigid_bodies_articulations/collision.html) documents approximation and filtering options.

For selective contact, enumerate the intended floor/bin/bucket/wheel shapes and verify the final collision pairs. Avoid disabling a whole vehicle hierarchy when the wheel and bucket still need particle contact. After a shape/filter change, a successful one-step initialization only proves cooking/startup; bucket penetration, wheel loading, and long-run stability require motion checks when the user requests them. Simplified chunk proxies are approximate support, not equivalent to granular contacts; see `chunk-physx-particles`.
