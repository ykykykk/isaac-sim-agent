"""ScriptNode controller for a spatially chunked PhysX Points particle set."""

import carb
import omni.physx
import omni.timeline
import omni.usd
from pxr import Gf, Usd, UsdGeom, Vt


_tick = 0
_chunks = None
_next_switch_tick = 0
_timeline_sub = None
_root_path = None
_stage = None


def _on_timeline_event(event):
    global _tick, _next_switch_tick
    if event.type != omni.timeline.TimelineEventType.STOP.value or _chunks is None:
        return
    stage = omni.usd.get_context().get_stage()
    if stage is None or (_stage is not None and stage is not _stage):
        return
    root = stage.GetPrimAtPath(_root_path)
    mode = root.GetAttribute("chunk:activationMode") if root else None
    if not mode or mode.Get() not in ("contact_latched", "prewarm_latched"):
        return
    if not all(e.IsValid() and c.IsValid() and p.IsValid() and v.IsValid() for e, c, _, _, _, p, v, _, _ in _chunks):
        return
    for enabled, collision, _, _, _, points, velocities, baked, _ in _chunks:
        enabled.Set(False)
        points.Set(baked)
        velocities.Set(Vt.Vec3fArray([Gf.Vec3f(0, 0, 0)] * len(baked)))
        collision.Set(True)
    _tick = 0
    _next_switch_tick = 0


def _tool_overlap_chunk(chunks, bucket, margin):
    """Return one inactive chunk whose expanded bounds meet a bucket collider."""
    bucket_prefix = str(bucket.GetPath()).rstrip("/")
    bucket_box = UsdGeom.BBoxCache(
        Usd.TimeCode.Default(), [UsdGeom.Tokens.default_, UsdGeom.Tokens.render]
    ).ComputeWorldBound(bucket).ComputeAlignedBox()
    bounds = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_])
    xforms = UsdGeom.XformCache()
    query = omni.physx.get_physx_scene_query_interface()
    for index, (enabled, collision, _, _, _, _, _, _, proxy) in enumerate(chunks):
        if enabled.Get() or not collision.Get():
            continue
        proxy_box = bounds.ComputeWorldBound(proxy).ComputeAlignedBox()
        if any(bucket_box.GetMax()[a] < proxy_box.GetMin()[a] - margin or
               bucket_box.GetMin()[a] > proxy_box.GetMax()[a] + margin for a in range(3)):
            continue
        transform = Gf.Transform(xforms.GetLocalToWorldTransform(proxy))
        center, scale, quat = transform.GetTranslation(), transform.GetScale(), transform.GetRotation().GetQuat()
        half = [abs(scale[a]) * 0.5 + margin for a in range(3)]
        found = [False]

        def on_hit(hit):
            hit_path = str(hit.collision)
            if hit_path == bucket_prefix or hit_path.startswith(bucket_prefix + "/"):
                found[0] = True
                return False
            return True

        query.overlap_box(carb.Float3(*half), carb.Float3(*center),
                          carb.Float4(*quat.GetImaginary(), quat.GetReal()), on_hit, False)
        if found[0]:
            return index
    return None


def setup(db):
    global _tick, _chunks, _next_switch_tick, _timeline_sub, _root_path, _stage
    _tick = 0
    _chunks = None
    _next_switch_tick = 0
    _stage = None
    _root_path = str(db.node.get_prim_path()).rsplit("/", 2)[0] + "/Chunks"
    _timeline_sub = omni.timeline.get_timeline_interface().get_timeline_event_stream().create_subscription_to_pop(
        _on_timeline_event, name="particle_chunk_reset_on_stop"
    )


def cleanup(db):
    global _tick, _chunks, _next_switch_tick, _timeline_sub, _root_path, _stage
    _timeline_sub = None
    _chunks = None
    _stage = None
    _root_path = None
    _tick = 0
    _next_switch_tick = 0


def compute(db):
    global _tick, _chunks, _next_switch_tick, _stage
    _tick += 1
    stage = omni.usd.get_context().get_stage()
    graph_path = str(db.node.get_prim_path()).rsplit("/", 2)[0]
    root = stage.GetPrimAtPath(graph_path + "/Chunks")
    if not root:
        raise RuntimeError("Chunk root is missing beside the controller graph")
    interval = root.GetAttribute("chunk:updateEvery").Get()
    if not interval or interval < 1:
        raise RuntimeError("chunk:updateEvery must be positive")

    if _chunks is None:
        _stage = stage
        _chunks = []
        for chunk in root.GetChildren():
            particle = chunk.GetChild("Particles")
            proxy = chunk.GetChild("Proxy")
            if not particle or not proxy:
                continue
            points = UsdGeom.Points(particle)
            raw_points = points.GetPointsAttr().Get()
            if raw_points is None:
                continue
            baked = Vt.Vec3fArray(raw_points)
            def value(new_name, old_name):
                attribute = chunk.GetAttribute(new_name) or chunk.GetAttribute(old_name)
                return attribute.Get()
            _chunks.append((
                particle.GetAttribute("physxParticle:particleEnabled"),
                proxy.GetAttribute("physics:collisionEnabled"),
                value("chunk:count", "pile:count"),
                value("chunk:boundsMin", "pile:boundsMin"),
                value("chunk:boundsMax", "pile:boundsMax"),
                points.GetPointsAttr(),
                points.GetVelocitiesAttr(),
                baked,
                proxy,
            ))
            if not particle.GetAttribute("physxParticle:particleEnabled").Get() and not proxy.GetAttribute("physics:collisionEnabled").Get():
                proxy.GetAttribute("physics:collisionEnabled").Set(True)

    if not _chunks:
        return True

    if _tick != 1 and _tick % interval:
        return True
    if _tick < _next_switch_tick:
        return True

    bucket = stage.GetPrimAtPath(root.GetAttribute("chunk:bucketPath").Get())
    if not bucket:
        raise RuntimeError("Configured bucket prim is missing")
    mode = root.GetAttribute("chunk:activationMode")
    if mode and mode.Get() in ("contact_latched", "prewarm_latched"):
        margin = root.GetAttribute("chunk:prewarmDistance").Get() if mode.Get() == "prewarm_latched" else 0.03
        if margin is None or margin < 0:
            raise RuntimeError("chunk:prewarmDistance must be nonnegative")
        incoming = _tool_overlap_chunk(_chunks, bucket, margin)
        if incoming is not None:
            enabled, collision, _, _, _, points, velocities, baked, _ = _chunks[incoming]
            points.Set(baked)
            velocities.Set(Vt.Vec3fArray([Gf.Vec3f(0, 0, 0)] * len(baked)))
            collision.Set(False)
            enabled.Set(True)
            _next_switch_tick = _tick + 5
        return True
    cache = UsdGeom.XformCache()
    world_pos = cache.GetLocalToWorldTransform(bucket).ExtractTranslation()
    pos = cache.GetLocalToWorldTransform(root).GetInverse().Transform(world_pos)
    radius_attr = root.GetAttribute("chunk:activationRadius")
    radius = radius_attr.Get() if radius_attr else 2.5
    if radius <= 0:
        raise RuntimeError("chunk:activationRadius must be positive")
    ranked = []
    distances = []
    for index, (enabled, _, count, low, high, _, _, _, _) in enumerate(_chunks):
        distance_sq = sum(max(low[a] - pos[a], 0, pos[a] - high[a]) ** 2 for a in range(3))
        distances.append(distance_sq)
        active = enabled.Get()
        if distance_sq <= (radius + (0.3 if active else 0.0)) ** 2:
            # Small hysteresis avoids rapid swaps when the bucket sits on a boundary.
            ranked.append((distance_sq - (0.04 if active else 0.0), index, count))
    ranked.sort()

    budget = root.GetAttribute("chunk:maxActive").Get()
    if not budget or budget < 1:
        raise RuntimeError("chunk:maxActive must be positive")
    # Leave room for one incoming chunk before retiring an outgoing chunk.
    steady_budget = max(budget - max(item[2] for item in _chunks), 0) or budget
    selected = set()
    total = 0
    for _, index, count in ranked:
        if total + count <= steady_budget:
            selected.add(index)
            total += count

    active = {index for index, (enabled, _, _, _, _, _, _, _, _) in enumerate(_chunks) if enabled.Get()}
    active_total = sum(_chunks[index][2] for index in active)
    incoming = next((index for _, index, count in ranked
                     if index in selected and index not in active and active_total + count <= budget), None)
    outgoing = max((index for index in active if index not in selected),
                   key=lambda index: distances[index], default=None)
    # One change per update avoids inserting/removing thousands of contacts at once.
    change = incoming if incoming is not None else outgoing
    for index, (enabled, collision, _, _, _, points, velocities, baked, _) in enumerate(_chunks):
        if index == change:
            if index == incoming:
                points.Set(baked)
                velocities.Set(Vt.Vec3fArray([Gf.Vec3f(0, 0, 0)] * len(baked)))
                collision.Set(False)
                enabled.Set(True)
                _next_switch_tick = _tick + 5
            else:
                enabled.Set(False)
                collision.Set(True)
                _next_switch_tick = _tick + 5
        elif collision.Get() == enabled.Get():
            collision.Set(not enabled.Get())
    return True
