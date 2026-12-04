"""Split one root-authored PhysX Points set into spatial sets in Isaac Sim.

Call build(...) from Isaac Sim with explicit prim paths and a new backup path.
"""

from pathlib import Path
import shutil

import numpy as np
import omni.graph.core as og
import omni.timeline
import omni.usd
from pxr import Gf, PhysxSchema, Sdf, Usd, UsdGeom, UsdPhysics, Vt


def split(indices, coordinates, chunk_size):
    if len(indices) <= chunk_size:
        yield indices
        return
    local = coordinates[indices]
    axis = int(np.argmax(np.ptp(local, axis=0)))
    middle = len(indices) // 2
    order = np.argpartition(local[:, axis], middle)
    yield from split(indices[order[:middle]], coordinates, chunk_size)
    yield from split(indices[order[middle:]], coordinates, chunk_size)


def build(source_path, bucket_path, backup_path, *, chunk_size=5000, max_active=50000,
          update_every=5, activation_radius=2.5, proxy_inset=0.06, controller_script_path=None):
    """Replace source Points after a new backup is copied; caller authorizes current-stage save."""
    if not omni.timeline.get_timeline_interface().is_stopped():
        raise RuntimeError("Stop the timeline before replacing the particle set")
    if min(chunk_size, max_active, update_every) < 1 or activation_radius <= 0 or proxy_inset < 0:
        raise ValueError("Chunk settings must be positive")
    stage = omni.usd.get_context().get_stage()
    root = stage.GetRootLayer()
    source = stage.GetPrimAtPath(source_path)
    if not source or source.GetTypeName() != "Points":
        raise RuntimeError(f"PhysX Points source not found: {source_path}")
    if not source.HasAPI(PhysxSchema.PhysxParticleSetAPI) or not source.HasAPI(PhysxSchema.PhysxParticleAPI):
        raise RuntimeError("Source must be a PhysX particle Points set")
    base = str(source.GetPath().GetParentPath())
    chunks_path = base + "/Chunks"
    graph_path = base + "/ChunkController"
    if stage.GetPrimAtPath(chunks_path) or stage.GetPrimAtPath(graph_path):
        raise RuntimeError("Chunked pile already exists under this parent")
    if root.GetPrimAtPath(source_path) is None:
        raise RuntimeError("Source Points must be authored in the stage root layer")
    if not stage.GetPrimAtPath(bucket_path):
        raise RuntimeError(f"Activation target not found: {bucket_path}")
    system_targets = source.GetRelationship("physxParticle:particleSystem").GetTargets()
    if len(system_targets) != 1:
        raise RuntimeError("Source must target exactly one particle system")
    points = UsdGeom.Points(source).GetPointsAttr().Get()
    velocities = UsdGeom.Points(source).GetVelocitiesAttr().Get()
    widths = UsdGeom.Points(source).GetWidthsAttr().Get()
    if not points or velocities is None or widths is None or len(points) != len(velocities) or len(widths) not in (1, len(points)):
        raise RuntimeError("Points, velocities, and widths must have compatible counts")
    coordinates = np.asarray(points)
    color = source.GetAttribute("primvars:displayColor").Get()
    if color and len(color) not in (1, len(points)):
        raise RuntimeError("Display colors must be constant or per particle")
    leaves = list(split(np.arange(len(points)), coordinates, chunk_size))
    fluid_raw = source.GetAttribute("physxParticle:fluid").Get()
    fluid = False if fluid_raw is None else bool(fluid_raw)
    if fluid:
        raise RuntimeError("This chunk/proxy workflow is for granular particles, not fluids")
    group_raw = source.GetAttribute("physxParticle:particleGroup").Get()
    group = 0 if group_raw is None else int(group_raw)
    self_collision_raw = source.GetAttribute("physxParticle:selfCollision").Get()
    self_collision = True if self_collision_raw is None else bool(self_collision_raw)
    density = source.GetAttribute("physics:density").Get()
    mass = source.GetAttribute("physics:mass").Get()
    source_transform = UsdGeom.Xformable(source).GetLocalTransformation()
    script = Path(controller_script_path or Path(__file__).with_name("particle_chunk_controller.py")).resolve()
    if not script.is_file():
        raise FileNotFoundError(script)
    backup = Path(backup_path).resolve()
    origin = Path(root.realPath).resolve()
    if not origin.is_file() or backup == origin or backup.exists() or backup.parent != origin.parent:
        raise RuntimeError("Use a new backup file beside the saved stage so relative assets resolve")
    if not root.Save():
        raise RuntimeError("Could not save the current stage before backup")
    shutil.copy2(origin, backup)

    with Usd.EditContext(stage, root):
        chunks = UsdGeom.Xform.Define(stage, chunks_path)
        chunks.AddTransformOp().Set(source_transform)
        config = chunks.GetPrim()
        config.CreateAttribute("chunk:bucketPath", Sdf.ValueTypeNames.String).Set(bucket_path)
        config.CreateAttribute("chunk:maxActive", Sdf.ValueTypeNames.Int).Set(max_active)
        config.CreateAttribute("chunk:updateEvery", Sdf.ValueTypeNames.Int).Set(update_every)
        config.CreateAttribute("chunk:activationRadius", Sdf.ValueTypeNames.Float).Set(activation_radius)
        for number, indices in enumerate(leaves):
            path = f"{chunks_path}/Chunk_{number:03d}"
            prim = UsdGeom.Xform.Define(stage, path).GetPrim()
            local = coordinates[indices]
            low, high = local.min(axis=0), local.max(axis=0)
            prim.CreateAttribute("chunk:count", Sdf.ValueTypeNames.Int).Set(len(indices))
            prim.CreateAttribute("chunk:boundsMin", Sdf.ValueTypeNames.Float3).Set(Gf.Vec3f(*map(float, low)))
            prim.CreateAttribute("chunk:boundsMax", Sdf.ValueTypeNames.Float3).Set(Gf.Vec3f(*map(float, high)))

            particle = UsdGeom.Points.Define(stage, path + "/Particles")
            particle.CreatePointsAttr(Vt.Vec3fArray([points[int(i)] for i in indices]))
            particle.CreateVelocitiesAttr(Vt.Vec3fArray([velocities[int(i)] for i in indices]))
            particle.CreateWidthsAttr(Vt.FloatArray([widths[0]] * len(indices) if len(widths) == 1
                                                    else [widths[int(i)] for i in indices]))
            if color:
                particle.CreateDisplayColorAttr(color if len(color) == 1
                                                else Vt.Vec3fArray([color[int(i)] for i in indices]))
            particle_prim = particle.GetPrim()
            PhysxSchema.PhysxParticleSetAPI.Apply(particle_prim).CreateFluidAttr(fluid)
            api = PhysxSchema.PhysxParticleAPI.Apply(particle_prim)
            api.CreateParticleEnabledAttr(False)
            api.CreateParticleGroupAttr(group)
            api.CreateSelfCollisionAttr(self_collision)
            api.CreateParticleSystemRel().SetTargets(system_targets)
            if mass and mass > 0:
                UsdPhysics.MassAPI.Apply(particle_prim).CreateMassAttr(mass * len(indices) / len(points))
            elif density is not None:
                UsdPhysics.MassAPI.Apply(particle_prim).CreateDensityAttr(density)

            # Inset boxes are coarse support; use surface proxies if edges prove inaccurate.
            proxy = UsdGeom.Cube.Define(stage, path + "/Proxy")
            proxy.CreateSizeAttr(1.0)
            proxy.CreateVisibilityAttr("invisible")
            transform = UsdGeom.Xformable(proxy)
            transform.AddTranslateOp().Set(Gf.Vec3f(*map(float, (low + high) / 2)))
            transform.AddScaleOp().Set(Gf.Vec3f(*map(float, np.maximum(high - low - 2 * proxy_inset, 0.05))))
            UsdPhysics.CollisionAPI.Apply(proxy.GetPrim()).CreateCollisionEnabledAttr(True)

        keys = og.Controller.Keys
        og.Controller.edit(
            {"graph_path": graph_path, "pipeline_stage": og.GraphPipelineStage.GRAPH_PIPELINE_STAGE_ONDEMAND},
            {
                keys.CREATE_NODES: [("step", "isaacsim.core.nodes.OnPhysicsStep"), ("select", "omni.graph.scriptnode.ScriptNode")],
                keys.SET_VALUES: [("select.inputs:usePath", True), ("select.inputs:scriptPath", str(script))],
                keys.CONNECT: [("step.outputs:step", "select.inputs:execIn")],
            },
        )
        if not stage.RemovePrim(source_path):
            raise RuntimeError("Could not remove the original Points set")
        if stage.GetPrimAtPath(source_path):
            raise RuntimeError("Source remains composed after removing its root-layer prim")
    if not root.Save():
        raise RuntimeError("Chunked stage save failed; use the backup before retrying")
    print(f"Saved {len(points)} particles in {len(leaves)} chunks; max active {max_active}; backup {backup}")
