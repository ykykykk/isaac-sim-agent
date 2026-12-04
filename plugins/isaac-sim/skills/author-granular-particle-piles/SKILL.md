---
name: author-granular-particle-piles
description: Create or reshape an Isaac Sim granular PhysX particle pile, including volume, diameter, staggered initial packing, small jitter, and visual Points. Use when authoring the initial distribution, not when merely tuning an existing pile or saving a settled pose.
---

# Author granular particle piles

Use the active stage, its units/up axis, ground height, collision boundaries, and the user's requested dimensions. Choose physical diameter and initial center spacing before estimating count; for a fixed volume, count grows approximately with inverse spacing cubed. Report the realized count and bounds rather than equating a nominal box with a settled heap.

Create `UsdGeom.Points` with `PhysxParticleSetAPI`/`PhysxParticleAPI` linked to the intended GPU `PhysxParticleSystem`. Give each point a matching velocity and a render width; when writing explicit widths, provide one per point. For a small-stone pile, use solid (`fluid=false`) particles and a PBD material whose friction and cohesion/adhesion are selected separately. See `tune-physx-particle-performance` for behavior and cost, and `configure-gpu-particle-collisions` for support surfaces.

For an orderly initial volume, offset alternate horizontal layers and add small deterministic in-plane jitter so edge particles do not form tall aligned columns. Keep center separation above the physical contact diameter and avoid starting inside the floor or bucket; a tiny seeded initial velocity can break symmetry, but it cannot repair large overlaps. Record the seed and realized spacing. The first-frame box height is not a promise of the post-settling height. When the user wants the settled arrangement to become the new start state, use `bake-physx-particle-state` rather than treating a paused simulation as saved initial positions.

This skill is a layout method, not a fixed particle generator: choose dimensions, spacing, material, and particle count from the current task, and leave visual/long-run settling acceptance to the user unless requested.
