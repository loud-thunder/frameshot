from __future__ import annotations

import math
from typing import Iterable

import bpy
from mathutils import Vector

_GEOMETRY_TYPES = {"MESH", "CURVE", "SURFACE", "META", "FONT", "VOLUME", "GPENCIL", "GREASEPENCIL"}


def iter_collection_objects(collection: bpy.types.Collection) -> Iterable[bpy.types.Object]:
    """Yield unique objects in `collection` and all nested child collections."""
    seen: set[int] = set()

    def _walk(col: bpy.types.Collection) -> Iterable[bpy.types.Object]:
        for obj in col.objects:
            ptr = obj.as_pointer()
            if ptr not in seen:
                seen.add(ptr)
                yield obj
        for child in col.children:
            yield from _walk(child)

    yield from _walk(collection)


def get_collection_bounds(collection: bpy.types.Collection) -> tuple[Vector, float, int]:
    """Compute world-space AABB center and bounding-sphere radius for `collection`.

    Returns `(center, radius, object_count)`.
    Falls back to `(Vector((0, 0, 0)), 1.0, 0)` when the collection has no objects.
    """
    all_objects = list(iter_collection_objects(collection))
    if not all_objects:
        return Vector((0.0, 0.0, 0.0)), 1.0, 0

    geom_objects = [obj for obj in all_objects if obj.type in _GEOMETRY_TYPES]
    targets = geom_objects if geom_objects else all_objects

    min_co = Vector((math.inf, math.inf, math.inf))
    max_co = Vector((-math.inf, -math.inf, -math.inf))
    has_points = False

    for obj in targets:
        if obj.type in _GEOMETRY_TYPES and obj.bound_box:
            mat = obj.matrix_world
            for corner in obj.bound_box:
                world_pt = mat @ Vector(corner)
                min_co.x = min(min_co.x, world_pt.x)
                min_co.y = min(min_co.y, world_pt.y)
                min_co.z = min(min_co.z, world_pt.z)
                max_co.x = max(max_co.x, world_pt.x)
                max_co.y = max(max_co.y, world_pt.y)
                max_co.z = max(max_co.z, world_pt.z)
                has_points = True
        else:
            loc = obj.matrix_world.translation
            min_co.x = min(min_co.x, loc.x)
            min_co.y = min(min_co.y, loc.y)
            min_co.z = min(min_co.z, loc.z)
            max_co.x = max(max_co.x, loc.x)
            max_co.y = max(max_co.y, loc.y)
            max_co.z = max(max_co.z, loc.z)
            has_points = True

    if not has_points:
        return Vector((0.0, 0.0, 0.0)), 1.0, len(all_objects)

    center = (min_co + max_co) * 0.5
    radius = (max_co - min_co).length * 0.5
    return center, max(radius, 0.25), len(all_objects)


def compute_camera_distance(
    radius: float,
    lens_mm: float = 50.0,
    sensor_width_mm: float = 36.0,
    padding: float = 1.35,
) -> float:
    """Compute camera distance so a sphere of `radius` fits cleanly in frame."""
    safe_lens = max(lens_mm, 1.0)
    safe_sensor = max(sensor_width_mm, 1.0)
    half_fov = math.atan(safe_sensor / (2.0 * safe_lens))
    sin_half = max(math.sin(half_fov), 1e-4)
    return (max(radius, 0.1) / sin_half) * max(padding, 0.1)
