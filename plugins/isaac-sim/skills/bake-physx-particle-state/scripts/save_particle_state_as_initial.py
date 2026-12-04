"""Bake the current PhysX particle arrangement as a reusable spawn state.

Isaac Sim Script Editor usage:
1. Pause the simulation at the arrangement you want, then Run this file.
2. Press Stop, then Run the same file again. The second run backs up and saves.

Supports PhysX particle sets authored as either Points or PointInstancer. The
capture lives in this Isaac Sim process, so repeat step 1 after restarting
Isaac Sim, switching stages, or changing the particle count. Running while
stopped without a capture saves the currently authored USD positions only.
"""

from __future__ import annotations

import builtins
from datetime import datetime
from pathlib import Path

import numpy as np
import omni.timeline
import omni.usd
from pxr import Gf, Sdf, Usd, Vt


# Set this only if the stage contains more than one PhysX particle set.
PARTICLE_ROOT = None  # Example: "/World/ParticleTests/Pile_80mm/Particles"

# For an unsaved (anonymous) stage, set a NEW local .usd path here before
# capturing. A saved stage always writes back to its existing file.
SAVE_AS_IF_UNSAVED = None

_CAPTURE_KEY = "_isaac_physx_particle_bake_capture_v2"


def _local_stage_file(stage):
    layer = stage.GetRootLayer()
    if layer.anonymous or not layer.realPath:
        return None
    path = Path(layer.realPath).resolve()
    return path if path.is_file() else None


def _particle_sets(stage, root_path=None):
    root_path = root_path or PARTICLE_ROOT
    candidates = []
    for prim in stage.Traverse():
        if prim.GetTypeName() not in ("Points", "PointInstancer"):
            continue
        if "PhysxParticleSetAPI" in prim.GetAppliedSchemas() or prim.GetAttribute(
            "physxParticle:particleEnabled"
        ):
            candidates.append(prim)
    if root_path:
        root = stage.GetPrimAtPath(root_path)
        if not root:
            raise RuntimeError(f"Particle root does not exist: {root_path}")
        root_path = str(root.GetPath())
        candidates = [
            p for p in candidates
            if str(p.GetPath()) == root_path or str(p.GetPath()).startswith(root_path + "/")
        ]
    if not candidates:
        raise RuntimeError("No PhysX Points or PointInstancer particle set was found")
    if not root_path and len(candidates) > 1:
        paths = [str(p.GetPath()) for p in candidates[:5]]
        raise RuntimeError(f"Found {len(candidates)} particle sets. Set PARTICLE_ROOT above. Examples: {paths}")
    return candidates


def _position_attr(prim):
    return prim.GetAttribute("positions" if prim.GetTypeName() == "PointInstancer" else "points")


def _read_positions(prims):
    result = {}
    for prim in prims:
        attr = _position_attr(prim)
        values = attr.Get() if attr else None
        if values is None or len(values) == 0:
            raise RuntimeError(f"No particle positions: {prim.GetPath()}")
        copy = Vt.Vec3fArray(values)
        if not np.isfinite(np.asarray(copy)).all():
            raise RuntimeError(f"Non-finite particle positions: {prim.GetPath()}")
        result[str(prim.GetPath())] = copy
    return result


def _capture(stage, prims):
    # Keep the actual stage object to prevent an old capture being applied to a
    # newly opened stage that happens to have the same file name and prim paths.
    captured = {
        "stage": stage,
        "root_identifier": stage.GetRootLayer().identifier,
        "positions": _read_positions(prims),
    }
    setattr(builtins, _CAPTURE_KEY, captured)
    count = sum(len(v) for v in captured["positions"].values())
    print(f"Captured {count:,} visible particles. Press Stop, then Run this file again to bake.")


def _snapshot_for_stopped_stage(stage, prims):
    pending = getattr(builtins, _CAPTURE_KEY, None)
    paths = {str(p.GetPath()) for p in prims}
    if pending is None:
        print("No paused capture found; using the positions currently authored in USD.")
        return _read_positions(prims), False
    if pending["stage"] is not stage or pending["root_identifier"] != stage.GetRootLayer().identifier:
        raise RuntimeError("Stage changed after capture. Pause and Run again to capture this stage.")
    positions = pending["positions"]
    if set(positions) != paths:
        raise RuntimeError("Particle set paths changed after capture. Pause and Run again.")
    for prim in prims:
        current = _position_attr(prim).Get()
        if current is None or len(current) != len(positions[str(prim.GetPath())]):
            raise RuntimeError(f"Particle count changed after capture: {prim.GetPath()}")
    return positions, True


def _save_path(stage):
    existing = _local_stage_file(stage)
    if existing is not None:
        return existing, False
    if not SAVE_AS_IF_UNSAVED:
        print(
            "Stage is unsaved or non-local. Set SAVE_AS_IF_UNSAVED near the top of "
            "this file to a NEW local .usd path, then Run again. Nothing was changed."
        )
        return None, False
    target = Path(SAVE_AS_IF_UNSAVED).expanduser().resolve()
    if target.suffix.lower() not in (".usd", ".usda", ".usdc"):
        raise RuntimeError("SAVE_AS_IF_UNSAVED must end with .usd, .usda or .usdc")
    if target.exists() or not target.parent.is_dir():
        raise RuntimeError(f"SAVE_AS_IF_UNSAVED must be a new file in an existing folder: {target}")
    return target, True


def _update_chunk_proxy(prim, positions):
    chunk = prim.GetParent()
    proxy = chunk.GetChild("Proxy")
    if not proxy:
        return
    low, high = positions.min(axis=0), positions.max(axis=0)
    low_attr = chunk.GetAttribute("chunk:boundsMin") or chunk.GetAttribute("pile:boundsMin")
    high_attr = chunk.GetAttribute("chunk:boundsMax") or chunk.GetAttribute("pile:boundsMax")
    scale_attr = proxy.GetAttribute("xformOp:scale")
    translate_attr = proxy.GetAttribute("xformOp:translate")
    collision_attr = proxy.GetAttribute("physics:collisionEnabled")
    if not all((low_attr, high_attr, scale_attr, translate_attr, collision_attr)):
        raise RuntimeError(f"Incomplete chunk proxy metadata: {chunk.GetPath()}")
    low_val = low_attr.Get()
    high_val = high_attr.Get()
    scale_val = scale_attr.Get()
    if low_val is None or high_val is None or scale_val is None:
        raise RuntimeError(f"Incomplete chunk proxy metadata: {chunk.GetPath()}")
    previous_span = np.asarray(high_val) - np.asarray(low_val)
    inset = np.maximum((previous_span - np.asarray(scale_val)) / 2, 0)
    low_attr.Set(Gf.Vec3f(*map(float, low)))
    high_attr.Set(Gf.Vec3f(*map(float, high)))
    translate_attr.Set(Gf.Vec3f(*map(float, (low + high) / 2)))
    scale_attr.Set(Gf.Vec3f(*map(float, np.maximum(high - low - 2 * inset, 0.05))))
    enabled_attr = prim.GetAttribute("physxParticle:particleEnabled")
    if enabled_attr:
        enabled_attr.Set(False)
    collision_attr.Set(True)


def _write_spawn_state(stage, prims, positions):
    root_layer = stage.GetRootLayer()
    with Usd.EditContext(stage, root_layer):
        for prim in prims:
            path = str(prim.GetPath())
            saved = positions[path]
            pos_attr = _position_attr(prim)
            vel_attr = prim.GetAttribute("velocities")
            if not vel_attr:
                raise RuntimeError(f"Missing velocities attribute: {path}")
            if pos_attr.GetTimeSamples() or vel_attr.GetTimeSamples():
                raise RuntimeError(f"Time-sampled particle attributes need manual review: {path}")
            old_vel = vel_attr.Get()
            if old_vel is not None and len(old_vel) not in (0, len(saved)):
                raise RuntimeError(f"Position/velocity count mismatch: {path}")
            zeros = Vt.Vec3fArray.FromNumpy(np.zeros((len(saved), 3), dtype=np.float32))
            if not pos_attr.Set(saved) or not vel_attr.Set(zeros):
                raise RuntimeError(f"Could not author the new spawn state: {path}")
            coordinates = np.asarray(saved)
            padding = 0.0
            system_rel = prim.GetRelationship("physxParticle:particleSystem")
            targets = system_rel.GetTargets() if system_rel else []
            if targets:
                system = stage.GetPrimAtPath(targets[0])
                offset_attr = system.GetAttribute("particleContactOffset") if system else None
                if offset_attr and offset_attr.Get() is not None:
                    padding = max(padding, float(offset_attr.Get()))
            if prim.GetTypeName() == "Points":
                widths_attr = prim.GetAttribute("widths")
                widths = widths_attr.Get() if widths_attr else None
                if widths is not None and len(widths) > 0:
                    padding = max(padding, float(max(widths)) / 2)
            extent_attr = prim.GetAttribute("extent")
            if extent_attr:
                low = coordinates.min(axis=0) - padding
                high = coordinates.max(axis=0) + padding
                extent_attr.Set([Gf.Vec3f(*map(float, low)), Gf.Vec3f(*map(float, high))])
            _update_chunk_proxy(prim, coordinates)


def _verify_saved_file(path, positions):
    # Open an independent disk copy; FindOrOpen could return the live dirty layer.
    disk_layer = Sdf.Layer.OpenAsAnonymous(str(path))
    if disk_layer is None:
        raise RuntimeError(f"Could not reopen saved USD: {path}")
    disk_stage = Usd.Stage.Open(disk_layer, load=Usd.Stage.LoadNone)
    for prim_path, captured in positions.items():
        prim = disk_stage.GetPrimAtPath(prim_path)
        if not prim:
            raise RuntimeError(f"Saved particle set missing: {prim_path}")
        actual = _position_attr(prim).Get()
        velocities = prim.GetAttribute("velocities").Get()
        if actual is None or not np.array_equal(np.asarray(actual), np.asarray(captured)):
            raise RuntimeError(f"Saved particle positions differ: {prim_path}")
        if velocities is None or len(velocities) != len(captured) or np.any(np.asarray(velocities)):
            raise RuntimeError(f"Saved particle velocities are not zero: {prim_path}")


def save_particle_state_as_initial(root_path=None, *, expected_stage_path=None, backup_path=None):
    context = omni.usd.get_context()
    stage = context.get_stage()
    if stage is None:
        print("Open the particle stage in Isaac Sim, then Run this file again.")
        return
    current_path = _local_stage_file(stage)
    if expected_stage_path is not None:
        expected = str(expected_stage_path)
        if expected != stage.GetRootLayer().identifier and (
            current_path is None or current_path != Path(expected).resolve()
        ):
            raise RuntimeError(f"Different stage is open: {stage.GetRootLayer().identifier}")
    prims = _particle_sets(stage, root_path)
    timeline = omni.timeline.get_timeline_interface()
    if not timeline.is_stopped():
        if timeline.is_playing():
            timeline.pause()
        _capture(stage, prims)
        return

    positions, had_capture = _snapshot_for_stopped_stage(stage, prims)
    path, save_as = _save_path(stage)
    if path is None:
        return
    selected_backup = None
    if not save_as:
        selected_backup = Path(backup_path).resolve() if backup_path else path.with_name(
            f"{path.stem}_before_particle_bake_{datetime.now():%Y%m%d_%H%M%S_%f}{path.suffix}"
        )
        if selected_backup.parent != path.parent or selected_backup.exists():
            raise RuntimeError("Backup must be a new file beside the stage")
        if not stage.GetRootLayer().Export(str(selected_backup)):
            raise RuntimeError(f"Could not create the pre-bake backup: {selected_backup}")
    elif backup_path:
        raise RuntimeError("An unsaved stage has no previous file to back up")

    root_layer = stage.GetRootLayer()
    rollback = Sdf.Layer.CreateAnonymous("before_particle_bake.usda")
    rollback.TransferContent(root_layer)
    try:
        _write_spawn_state(stage, prims, positions)
        if save_as:
            if not context.save_as_stage(str(path)):
                raise RuntimeError(f"Save As failed: {path}")
        elif not root_layer.Save():
            raise RuntimeError(f"USD save failed: {path}")
        _verify_saved_file(path, positions)
    except Exception:
        root_layer.TransferContent(rollback)
        raise
    if had_capture:
        delattr(builtins, _CAPTURE_KEY)
    count = sum(len(v) for v in positions.values())
    print(f"Baked and verified {count:,} zero-velocity particles: {path}")
    if selected_backup:
        print(f"Previous state backup: {selected_backup}")


def run_manually():
    save_particle_state_as_initial()


if globals().get("__name__", "__main__") == "__main__":
    run_manually()
