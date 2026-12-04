from __future__ import annotations

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
CHUNK_DIR = ROOT / "plugins/isaac-sim/skills/chunk-physx-particles/scripts"
BAKE_DIR = ROOT / "plugins/isaac-sim/skills/bake-physx-particle-state/scripts"


def _install_fake_omniverse_modules():
    """Provide minimal mocked carb/omni/pxr modules for offline unit tests."""
    carb = types.ModuleType("carb")
    carb.Float3 = lambda *a: tuple(a)
    carb.Float4 = lambda *a: tuple(a)

    omni = types.ModuleType("omni")
    omni.__path__ = []
    omni_timeline = types.ModuleType("omni.timeline")
    omni_timeline.TimelineEventType = types.SimpleNamespace(STOP=types.SimpleNamespace(value=1))
    omni_usd = types.ModuleType("omni.usd")
    omni_physx = types.ModuleType("omni.physx")
    omni_graph = types.ModuleType("omni.graph")
    omni_graph.__path__ = []
    omni_graph_core = types.ModuleType("omni.graph.core")
    omni.timeline = omni_timeline
    omni.usd = omni_usd
    omni.physx = omni_physx
    omni.graph = omni_graph
    omni_graph.core = omni_graph_core

    class _FakeVec3:
        def __init__(self, *args):
            self._vals = args

        def __getitem__(self, idx):
            return self._vals[idx]

    class _FakeAlignedBox:
        def __init__(self, mn=(0.0, 0.0, 0.0), mx=(1.0, 1.0, 1.0)):
            self._mn = mn
            self._mx = mx

        def GetMin(self):
            return self._mn

        def GetMax(self):
            return self._mx

    class _FakeBBoxCache:
        def __init__(self, *args, **kwargs):
            pass

        def ComputeWorldBound(self, prim):
            box = getattr(prim, "_box", _FakeAlignedBox())
            return types.SimpleNamespace(ComputeAlignedBox=lambda: box)

    class _FakeXformCache:
        def GetLocalToWorldTransform(self, prim):
            return getattr(prim, "_xform", None)

    class _FakeTransform:
        def __init__(self, xform):
            pass

        def GetTranslation(self):
            return (0.0, 0.0, 0.0)

        def GetScale(self):
            return (1.0, 1.0, 1.0)

        def GetRotation(self):
            return types.SimpleNamespace(
                GetQuat=lambda: types.SimpleNamespace(GetImaginary=lambda: (0.0, 0.0, 0.0), GetReal=lambda: 1.0)
            )

    pxr = types.ModuleType("pxr")
    pxr.Gf = types.SimpleNamespace(Vec3f=_FakeVec3, Transform=_FakeTransform)
    pxr.Sdf = types.SimpleNamespace(Layer=types.SimpleNamespace(OpenAsAnonymous=lambda p: None, CreateAnonymous=lambda n: None))
    pxr.Usd = types.SimpleNamespace(
        TimeCode=types.SimpleNamespace(Default=lambda: 0.0),
        EditContext=mock.MagicMock(),
        Stage=types.SimpleNamespace(LoadNone=0, Open=lambda *a, **k: None),
    )
    pxr.UsdGeom = types.SimpleNamespace(
        Tokens=types.SimpleNamespace(default_="default", render="render"),
        BBoxCache=_FakeBBoxCache,
        XformCache=_FakeXformCache,
        Points=lambda prim: prim,
    )
    pxr.UsdPhysics = types.SimpleNamespace()
    pxr.PhysxSchema = types.SimpleNamespace(PhysxParticleSetAPI="PhysxParticleSetAPI", PhysxParticleAPI="PhysxParticleAPI")
    pxr.Vt = types.SimpleNamespace(Vec3fArray=lambda v: list(v))

    return {
        "carb": carb,
        "omni": omni,
        "omni.timeline": omni_timeline,
        "omni.usd": omni_usd,
        "omni.physx": omni_physx,
        "omni.graph": omni_graph,
        "omni.graph.core": omni_graph_core,
        "pxr": pxr,
    }


def _load_module(name: str, path: Path, fake_modules: dict):
    with mock.patch.dict(sys.modules, fake_modules):
        spec = importlib.util.spec_from_file_location(name, str(path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod


class _FakeAttr:
    def __init__(self, value=None, valid=True):
        self._value = value
        self._valid = valid

    def Get(self):
        return self._value

    def Set(self, value):
        self._value = value
        return True

    def IsValid(self):
        return self._valid


class _FakePrim:
    def __init__(self, path: str, attrs: dict | None = None, children: dict | None = None, parent=None, type_name="Points"):
        self._path = path
        self._attrs = attrs or {}
        self._children = children or {}
        self._parent = parent
        self._type_name = type_name

    def GetPath(self):
        return self._path

    def GetParent(self):
        return self._parent

    def GetChild(self, name: str):
        return self._children.get(name)

    def GetChildren(self):
        return list(self._children.values())

    def GetAttribute(self, name: str):
        return self._attrs.get(name)

    def GetTypeName(self):
        return self._type_name

    def HasAPI(self, api):
        return True

    def GetRelationship(self, name):
        return types.SimpleNamespace(GetTargets=lambda: ["/World/ParticleSystem"])


class ParticleScriptsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fake_mods = _install_fake_omniverse_modules()
        cls.builder = _load_module("test_build_particle_chunks", CHUNK_DIR / "build_particle_chunks.py", cls.fake_mods)
        cls.controller = _load_module("test_particle_chunk_controller", CHUNK_DIR / "particle_chunk_controller.py", cls.fake_mods)
        cls.baker = _load_module("test_save_particle_state", BAKE_DIR / "save_particle_state_as_initial.py", cls.fake_mods)

    def test_split_partitions_all_indices_within_chunk_size(self):
        coords = np.random.default_rng(7).uniform(-5.0, 5.0, size=(257, 3))
        leaves = list(self.builder.split(np.arange(len(coords)), coords, chunk_size=50))
        self.assertGreaterEqual(len(leaves), 6)
        merged = []
        for leaf in leaves:
            self.assertLessEqual(len(leaf), 50)
            merged.extend(int(i) for i in leaf)
        self.assertEqual(sorted(merged), list(range(len(coords))))

    def test_build_rejects_none_velocities_with_runtime_error(self):
        fake_source = types.SimpleNamespace(
            GetTypeName=lambda: "Points",
            HasAPI=lambda api: True,
            GetPath=lambda: types.SimpleNamespace(GetParentPath=lambda: "/World"),
            GetRelationship=lambda name: types.SimpleNamespace(GetTargets=lambda: ["/World/System"]),
            GetPointsAttr=lambda: _FakeAttr([(0.0, 0.0, 0.0)]),
            GetVelocitiesAttr=lambda: _FakeAttr(None),
            GetWidthsAttr=lambda: _FakeAttr([0.05]),
        )
        fake_stage = types.SimpleNamespace(
            GetRootLayer=lambda: types.SimpleNamespace(GetPrimAtPath=lambda p: fake_source),
            GetPrimAtPath=lambda p: fake_source if p in ("/World/Source", "/World/Bucket") else None,
        )
        self.fake_mods["omni.timeline"].get_timeline_interface = lambda: types.SimpleNamespace(is_stopped=lambda: True)
        self.fake_mods["omni.usd"].get_context = lambda: types.SimpleNamespace(get_stage=lambda: fake_stage)
        self.fake_mods["pxr"].UsdGeom.Points = lambda prim: prim

        with self.assertRaises(RuntimeError) as ctx:
            self.builder.build("/World/Source", "/World/Bucket", "unused_backup.usd")
        self.assertIn("compatible counts", str(ctx.exception))

    def test_tool_overlap_chunk_matches_both_nested_and_direct_bucket_colliders(self):
        for hit_path in ("/World/Excavator/Bucket/collisions/Edge", "/World/Excavator/Bucket/Blade", "/World/Excavator/Bucket"):
            with self.subTest(hit_path=hit_path):
                bucket = _FakePrim("/World/Excavator/Bucket")
                proxy = _FakePrim("/World/Pile/Chunks/Chunk_000/Proxy")
                chunks = [(_FakeAttr(False), _FakeAttr(True), 10, (0, 0, 0), (1, 1, 1), None, None, None, proxy)]

                def fake_overlap(half, center, quat, on_hit, any_hit):
                    on_hit(types.SimpleNamespace(collision=hit_path))

                self.fake_mods["omni.physx"].get_physx_scene_query_interface = lambda: types.SimpleNamespace(
                    overlap_box=fake_overlap
                )
                idx = self.controller._tool_overlap_chunk(chunks, bucket, 0.03)
                self.assertEqual(0, idx)

    def test_controller_cleanup_and_timeline_stop_guard(self):
        self.controller._chunks = [
            (_FakeAttr(True, valid=False), _FakeAttr(False), 1, (0, 0, 0), (1, 1, 1), _FakeAttr([]), _FakeAttr([]), [], None)
        ]
        self.controller._root_path = "/World/Pile/Chunks"
        self.controller._stage = object()
        other_stage = types.SimpleNamespace(GetPrimAtPath=lambda p: _FakePrim(p, {"chunk:activationMode": _FakeAttr("contact_latched")}))
        self.fake_mods["omni.usd"].get_context = lambda: types.SimpleNamespace(get_stage=lambda: other_stage)
        # Wrong stage should safely no-op without raising or mutating invalid handles
        self.controller._on_timeline_event(types.SimpleNamespace(type=1))
        self.assertTrue(self.controller._chunks[0][0].Get())

        self.controller.cleanup(None)
        self.assertIsNone(self.controller._chunks)
        self.assertIsNone(self.controller._stage)
        self.assertIsNone(self.controller._timeline_sub)

    def test_controller_compute_empty_chunks_returns_true(self):
        root = _FakePrim("/World/Pile/Chunks", attrs={"chunk:updateEvery": _FakeAttr(5)}, children={})
        fake_stage = types.SimpleNamespace(GetPrimAtPath=lambda p: root if p == "/World/Pile/Chunks" else None)
        self.fake_mods["omni.usd"].get_context = lambda: types.SimpleNamespace(get_stage=lambda: fake_stage)
        self.controller._chunks = None
        self.controller._tick = 0
        db = types.SimpleNamespace(node=types.SimpleNamespace(get_prim_path=lambda: "/World/Pile/ChunkController/select"))
        self.assertTrue(self.controller.compute(db))

    def test_bake_update_chunk_proxy_rejects_none_metadata(self):
        proxy = _FakePrim(
            "/World/Chunks/Chunk_000/Proxy",
            attrs={
                "xformOp:scale": _FakeAttr(None),
                "xformOp:translate": _FakeAttr((0, 0, 0)),
                "physics:collisionEnabled": _FakeAttr(False),
            },
        )
        chunk = _FakePrim(
            "/World/Chunks/Chunk_000",
            attrs={"chunk:boundsMin": _FakeAttr((0, 0, 0)), "chunk:boundsMax": _FakeAttr((1, 1, 1))},
            children={"Proxy": proxy},
        )
        particles = _FakePrim("/World/Chunks/Chunk_000/Particles", parent=chunk)
        with self.assertRaises(RuntimeError) as ctx:
            self.baker._update_chunk_proxy(particles, np.zeros((3, 3), dtype=np.float32))
        self.assertIn("Incomplete chunk proxy metadata", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
