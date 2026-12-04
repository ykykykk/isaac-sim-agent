---
name: tune-physx-particle-performance
description: Tune Isaac Sim GPU PhysX granular-particle performance and small-stone behavior while separating friction, sticking, physics accuracy, and visible FPS. Use for slow, jittering, watery, or sticky particle piles and particle benchmark comparisons.
---

# Tune PhysX particle performance

First identify the actual particle count/diameter, `PhysicsScene` GPU mode and physics `dt`, particle-system offsets/neighborhood/solver settings, PBD material, collider count, and camera/render workload. Do not copy parameters from an earlier stage or treat display FPS as physics accuracy. Isaac Sim has separate app/render and physics clocks; a larger `dt` lowers physics work but increases contact error risk, and the minimum-frame-rate clamp can let simulation time lag wall time. See the [Isaac Sim 6.1 performance handbook](https://docs.isaacsim.omniverse.nvidia.com/6.1.0/reference_material/sim_performance_optimization_handbook.html).

For granular behavior, keep `fluid=false`; tune friction independently from cohesion, adhesion, and viscosity. Zeroing the latter removes explicit sticking terms, while high friction does not imply glue. Damping and depenetration/velocity caps affect settling and motion, so avoid using them as substitutes for contact friction. Relate `solidRestOffset` to physical size and keep `particleContactOffset` only as large as needed for robust neighbors; the interaction search radius is twice the particle contact offset. `maxNeighborhood`, `neighborhoodScale`, and solver iterations trade work against contact quality. See [Omni Physics particles](https://docs.omniverse.nvidia.com/kit/docs/omni_physics/110.1/dev_guide/particles/particles.html).

When optimizing, separate particle count/diameter, contact offsets, neighborhood size, solver iterations, physics frequency, CCD, collider complexity, and rendering into individually attributable changes. Keep self-collision when the pile's granular behavior depends on it. If a reduced physics frequency or simpler collider is chosen, explicitly leave tunneling, jitter, pile support, and bucket/wheel contact for validation. `chunk-physx-particles` is a distinct active-region approximation for very large sets; its strict active count is not by itself proof of FPS gain.

Use measured baseline/after values only when the task authorizes benchmarking. Otherwise report the edited values and the unverified tradeoffs without claiming speedup or physical fidelity.
