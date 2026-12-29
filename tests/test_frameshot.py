from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import bpy
from mathutils import Vector

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT.parent) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT.parent))

import frameshot  # noqa: E402
from frameshot import framing, rig  # noqa: E402


def _reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _create_cube_in_collection(name: str, location: tuple[float, float, float], col: bpy.types.Collection) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=2.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


class FrameshotTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        frameshot.register()

    @classmethod
    def tearDownClass(cls) -> None:
        frameshot.unregister()

    def setUp(self) -> None:
        _reset_scene()

    def test_register_unregister_roundtrip(self) -> None:
        frameshot.unregister()
        self.assertFalse(hasattr(bpy.types.Scene, "frameshot"))
        frameshot.register()
        self.assertTrue(hasattr(bpy.types.Scene, "frameshot"))

    def test_collection_bounds_empty_and_nested(self) -> None:
        empty_col = bpy.data.collections.new("EmptyCol")
        bpy.context.scene.collection.children.link(empty_col)
        center, radius, count = framing.get_collection_bounds(empty_col)
        self.assertEqual(count, 0)
        self.assertEqual(center, Vector((0.0, 0.0, 0.0)))
        self.assertEqual(radius, 1.0)

        parent_col = bpy.data.collections.new("ParentCol")
        child_col = bpy.data.collections.new("ChildCol")
        bpy.context.scene.collection.children.link(parent_col)
        parent_col.children.link(child_col)

        _create_cube_in_collection("CubeA", (0.0, 0.0, 0.0), parent_col)
        _create_cube_in_collection("CubeB", (4.0, 0.0, 0.0), child_col)
        bpy.context.view_layer.update()

        center, radius, count = framing.get_collection_bounds(parent_col)
        self.assertEqual(count, 2)
        self.assertAlmostEqual(center.x, 2.0, places=4)
        self.assertAlmostEqual(center.y, 0.0, places=4)
        self.assertAlmostEqual(center.z, 0.0, places=4)
        self.assertGreater(radius, 2.5)

    def test_orbit_rig_drivers(self) -> None:
        col = bpy.data.collections.new("Hero")
        bpy.context.scene.collection.children.link(col)
        _create_cube_in_collection("HeroCube", (3.0, -2.0, 1.0), col)

        scene = bpy.context.scene
        scene.frame_start = 1
        scene.frame_end = 101
        s = scene.frameshot
        s.target_collection = col
        s.mode = "ORBIT"
        s.azimuth = 0.0
        s.elevation = 0.0
        s.orbit_angle = 360.0
        s.easing = "0.0"

        res = bpy.ops.frameshot.create_rig()
        self.assertEqual(res, {"FINISHED"})

        pivot = bpy.context.active_object
        self.assertTrue(pivot.get("fs_is_rig"))
        self.assertIn(rig.RIGS_COLLECTION_NAME, [c.name for c in pivot.users_collection])
        self.assertAlmostEqual(pivot.location.x, 3.0, places=4)
        self.assertAlmostEqual(pivot.location.y, -2.0, places=4)
        self.assertAlmostEqual(pivot.location.z, 1.0, places=4)

        _, cam = rig.find_rig_from_object(pivot)
        self.assertIsNotNone(cam)
        self.assertEqual(cam.parent, pivot)
        self.assertEqual(scene.camera, cam)
        self.assertTrue(any(c.type == "TRACK_TO" and c.target == pivot for c in cam.constraints))

        scene.frame_set(1)
        self.assertAlmostEqual(pivot.rotation_euler.z, 0.0, places=4)

        scene.frame_set(51)
        self.assertAlmostEqual(pivot.rotation_euler.z, math.pi, places=4)

        scene.frame_set(101)
        self.assertAlmostEqual(pivot.rotation_euler.z, 2.0 * math.pi, places=4)

    def test_dolly_pan_spiral_static_modes(self) -> None:
        col = bpy.data.collections.new("Props")
        bpy.context.scene.collection.children.link(col)
        _create_cube_in_collection("Prop", (0.0, 0.0, 0.0), col)

        scene = bpy.context.scene
        scene.frame_start = 1
        scene.frame_end = 101
        s = scene.frameshot
        s.target_collection = col
        s.elevation = 0.0
        s.easing = "0.0"

        # DOLLY
        s.mode = "DOLLY"
        s.dolly_start = 2.0
        s.dolly_end = 0.5
        bpy.ops.frameshot.create_rig()
        pivot, cam = rig.find_rig_from_object(bpy.context.active_object)
        dist = float(pivot["fs_distance"])

        scene.frame_set(1)
        self.assertAlmostEqual(cam.location.y, -dist * 2.0, places=3)
        scene.frame_set(101)
        self.assertAlmostEqual(cam.location.y, -dist * 0.5, places=3)

        # Switch to PAN via rebuild_drivers
        bpy.ops.frameshot.rebuild_drivers(mode="PAN")
        span = float(pivot["fs_pan_span"])
        scene.frame_set(1)
        self.assertAlmostEqual(cam.location.x, -0.5 * dist * span, places=3)
        scene.frame_set(101)
        self.assertAlmostEqual(cam.location.x, 0.5 * dist * span, places=3)

        # Switch to SPIRAL
        pivot["fs_spiral_height"] = 4.0
        bpy.ops.frameshot.rebuild_drivers(mode="SPIRAL")
        scene.frame_set(1)
        self.assertAlmostEqual(cam.location.z, -2.0, places=3)
        scene.frame_set(101)
        self.assertAlmostEqual(cam.location.z, 2.0, places=3)

        # Switch to STATIC
        bpy.ops.frameshot.rebuild_drivers(mode="STATIC")
        scene.frame_set(50)
        self.assertAlmostEqual(cam.location.y, -dist, places=3)

    def test_reframe_and_delete(self) -> None:
        col = bpy.data.collections.new("Moving")
        bpy.context.scene.collection.children.link(col)
        cube = _create_cube_in_collection("Mover", (0.0, 0.0, 0.0), col)

        s = bpy.context.scene.frameshot
        s.target_collection = col
        s.mode = "STATIC"
        bpy.ops.frameshot.create_rig()
        pivot, cam = rig.find_rig_from_object(bpy.context.active_object)
        cam_name = cam.name
        pivot_name = pivot.name

        cube.location = (10.0, 5.0, 0.0)
        bpy.context.view_layer.update()
        res = bpy.ops.frameshot.reframe_rig()
        self.assertEqual(res, {"FINISHED"})
        self.assertAlmostEqual(pivot.location.x, 10.0, places=4)
        self.assertAlmostEqual(pivot.location.y, 5.0, places=4)

        res = bpy.ops.frameshot.delete_rig()
        self.assertEqual(res, {"FINISHED"})
        self.assertIsNone(bpy.data.objects.get(pivot_name))
        self.assertIsNone(bpy.data.objects.get(cam_name))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(FrameshotTestCase)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        sys.exit(1)
