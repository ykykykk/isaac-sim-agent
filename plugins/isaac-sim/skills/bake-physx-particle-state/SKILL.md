---
name: bake-physx-particle-state
description: Capture visible Isaac Sim PhysX Points or PointInstancer particles and save them as the next zero-velocity initial state. Use for a single particle set or a chunked pile when the user asks to freeze, bake, or make the current arrangement the spawn state.
---

# Bake PhysX particle state

Use the live stage selected by the user and follow `manage-isaac-sim-scene` for stage identity and save authority. Identify a PhysX `Points` or `PointInstancer` prim, or a parent containing particle sets. This workflow saves positions as authored spawn points and sets initial velocities to zero; it does not create a runtime freeze constraint. PointInstancer prototype indices and orientations are preserved.

For manual use, open [scripts/save_particle_state_as_initial.py](scripts/save_particle_state_as_initial.py) in Isaac Sim Script Editor and click **Run**. With one particle set, the script finds it automatically. With multiple sets, set `PARTICLE_ROOT` near the top to the chosen particle set or its parent. If the timeline is playing or paused, the first Run captures visible positions and pauses; press **Stop**, then Run again to save. If already stopped without a capture, one Run saves the currently authored USD positions, which may be the original spawn state rather than a settled pile. Manual saves create a uniquely named backup beside the stage automatically. For an anonymous stage, set `SAVE_AS_IF_UNSAVED` near the top to a new local USD path before capture; without it the script prints guidance and leaves the stage unchanged.

For scripted use, load the file and call `save_particle_state_as_initial(particle_root, expected_stage_path=..., backup_path=...)`. Preserve the same stage and particle root across the capture/Stop/save calls. The function creates a unique backup beside a saved stage unless given a new backup path there; it refuses to overwrite an existing backup.

For chunked sets produced by `chunk-physx-particles`, the script also updates each chunk's recorded bounds and inset collision box, and resets each chunk to inactive particles plus active static proxy. It reads the saved USD independently after writing to catch a failed save. A capture is valid only for the same open stage and unchanged particle-set paths/counts; repeat capture if those changed. Do not claim settled physics or visual correctness solely from a successful USD save.
