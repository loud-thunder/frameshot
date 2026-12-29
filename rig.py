from __future__ import annotations

import bpy

from . import drivers, framing

RIGS_COLLECTION_NAME = "Frameshot Rigs"


def get_or_create_rigs_collection(scene: bpy.types.Scene) -> bpy.types.Collection:
    """Return the top-level collection used to store Frameshot rigs."""
    col = bpy.data.collections.get(RIGS_COLLECTION_NAME)
    if col is None:
        col = bpy.data.collections.new(RIGS_COLLECTION_NAME)
        scene.collection.children.link(col)
    elif col.name not in scene.collection.children:
        scene.collection.children.link(col)
    return col


def _set_prop_with_ui(
    obj: bpy.types.Object,
    name: str,
    value: float | int | str | bool,
    *,
    min_val: float | int | None = None,
    max_val: float | int | None = None,
    soft_min: float | int | None = None,
    soft_max: float | int | None = None,
    description: str = "",
) -> None:
    obj[name] = value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        ui = obj.id_properties_ui(name)
        kwargs: dict[str, object] = {}
        if min_val is not None:
            kwargs["min"] = min_val
        if max_val is not None:
            kwargs["max"] = max_val
        if soft_min is not None:
            kwargs["soft_min"] = soft_min
        if soft_max is not None:
            kwargs["soft_max"] = soft_max
        if description:
            kwargs["description"] = description
        if kwargs:
            ui.update(**kwargs)


def find_rig_from_object(
    obj: bpy.types.Object | None,
) -> tuple[bpy.types.Object, bpy.types.Object | None] | None:
    """If `obj` is a Frameshot Pivot or its child Camera, return `(pivot, camera)`."""
    if obj is None:
        return None

    pivot: bpy.types.Object | None = None
    if obj.get("fs_is_rig"):
        pivot = obj
    elif obj.parent and obj.parent.get("fs_is_rig"):
        pivot = obj.parent

    if pivot is None:
        return None

    camera: bpy.types.Object | None = None
    for child in pivot.children:
        if child.type == "CAMERA" and child.get("fs_is_camera"):
            camera = child
            break
    if camera is None:
        for child in pivot.children:
            if child.type == "CAMERA":
                camera = child
                break
    return pivot, camera


def create_camera_rig(
    context: bpy.types.Context,
    collection: bpy.types.Collection,
    settings,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Create a Pivot Empty + tracked Camera rig around `collection`."""
    scene = context.scene
    rigs_col = get_or_create_rigs_collection(scene)

    center, radius, _obj_count = framing.get_collection_bounds(collection)

    cam_data = bpy.data.cameras.new(name=f"FS_Camera_{collection.name}")
    cam_data.lens = settings.lens
    distance = framing.compute_camera_distance(
        radius=radius,
        lens_mm=cam_data.lens,
        sensor_width_mm=cam_data.sensor_width,
        padding=settings.padding,
    )

    pivot = bpy.data.objects.new(f"FS_Pivot_{collection.name}", None)
    pivot.empty_display_type = "PLAIN_AXES"
    pivot.empty_display_size = max(0.25, radius * 0.25)
    pivot.location = center
    rigs_col.objects.link(pivot)

    cam_obj = bpy.data.objects.new(f"FS_Camera_{collection.name}", cam_data)
    rigs_col.objects.link(cam_obj)
    cam_obj.parent = pivot
    cam_obj["fs_is_camera"] = True

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.name = "Frameshot Track"
    track.target = pivot
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    f_start = scene.frame_start if settings.use_scene_range else settings.frame_start
    f_end = scene.frame_end if settings.use_scene_range else settings.frame_end
    if f_end <= f_start:
        f_end = f_start + 1

    _set_prop_with_ui(pivot, "fs_is_rig", True)
    _set_prop_with_ui(pivot, "fs_target_collection", collection.name)
    _set_prop_with_ui(pivot, "fs_mode", settings.mode)
    _set_prop_with_ui(
        pivot,
        "fs_padding",
        float(settings.padding),
        min_val=0.2,
        max_val=10.0,
        soft_min=0.8,
        soft_max=3.0,
        description="Framing margin multiplier",
    )
    _set_prop_with_ui(
        pivot,
        "fs_distance",
        float(distance),
        min_val=0.05,
        max_val=10000.0,
        soft_min=0.5,
        soft_max=500.0,
        description="Base camera distance from pivot",
    )
    _set_prop_with_ui(
        pivot,
        "fs_azimuth",
        float(settings.azimuth),
        min_val=-360.0,
        max_val=360.0,
        description="Starting horizontal angle (degrees)",
    )
    _set_prop_with_ui(
        pivot,
        "fs_elevation",
        float(settings.elevation),
        min_val=-85.0,
        max_val=85.0,
        description="Vertical elevation angle (degrees)",
    )
    _set_prop_with_ui(
        pivot,
        "fs_frame_start",
        int(f_start),
        min_val=-100000,
        max_val=100000,
        description="Animation start frame",
    )
    _set_prop_with_ui(
        pivot,
        "fs_frame_end",
        int(f_end),
        min_val=-100000,
        max_val=100000,
        description="Animation end frame",
    )
    _set_prop_with_ui(
        pivot,
        "fs_easing",
        float(settings.easing),
        min_val=0.0,
        max_val=1.0,
        description="0 = Linear, 1 = Smoothstep",
    )
    _set_prop_with_ui(
        pivot,
        "fs_orbit_angle",
        float(settings.orbit_angle),
        min_val=-1440.0,
        max_val=1440.0,
        description="Total orbit angle (degrees)",
    )
    _set_prop_with_ui(
        pivot,
        "fs_dolly_start",
        float(settings.dolly_start),
        min_val=0.05,
        max_val=20.0,
        description="Dolly start distance multiplier",
    )
    _set_prop_with_ui(
        pivot,
        "fs_dolly_end",
        float(settings.dolly_end),
        min_val=0.05,
        max_val=20.0,
        description="Dolly end distance multiplier",
    )
    _set_prop_with_ui(
        pivot,
        "fs_pan_span",
        float(settings.pan_span),
        min_val=0.05,
        max_val=20.0,
        description="Pan lateral sweep multiplier",
    )
    _set_prop_with_ui(
        pivot,
        "fs_spiral_height",
        float(settings.spiral_height),
        min_val=-500.0,
        max_val=500.0,
        description="Spiral vertical travel",
    )

    drivers.apply_mode_drivers(pivot, cam_obj, settings.mode)

    if settings.set_active_camera:
        scene.camera = cam_obj

    pivot.update_tag()
    cam_obj.update_tag()
    return pivot, cam_obj


def reframe_rig(pivot: bpy.types.Object) -> bool:
    """Recalculate target collection bounds and update `pivot` location & distance."""
    col_name = pivot.get("fs_target_collection", "")
    collection = bpy.data.collections.get(col_name) if col_name else None
    if collection is None:
        return False

    rig_pair = find_rig_from_object(pivot)
    cam_obj = rig_pair[1] if rig_pair else None

    center, radius, _ = framing.get_collection_bounds(collection)
    pivot.location = center
    pivot.empty_display_size = max(0.25, radius * 0.25)

    lens = cam_obj.data.lens if cam_obj and cam_obj.type == "CAMERA" else 50.0
    sensor = cam_obj.data.sensor_width if cam_obj and cam_obj.type == "CAMERA" else 36.0
    padding = float(pivot.get("fs_padding", 1.35))

    pivot["fs_distance"] = framing.compute_camera_distance(
        radius=radius,
        lens_mm=lens,
        sensor_width_mm=sensor,
        padding=padding,
    )
    pivot.update_tag()
    if cam_obj:
        cam_obj.update_tag()
    return True
