from __future__ import annotations

import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    IntProperty,
    PointerProperty,
)

MODE_ITEMS = (
    ("ORBIT", "Orbit / Turntable", "Orbit around the collection over the frame range"),
    ("STATIC", "Static / Hero Shot", "Fixed camera angle aimed at the collection"),
    ("DOLLY", "Dolly / Push-In", "Move closer or farther along the view axis"),
    ("PAN", "Pan / Fly-by", "Sweep laterally past the collection while tracking"),
    ("SPIRAL", "Spiral / Helix", "Orbit around the collection with vertical rise or descent"),
)

EASING_ITEMS = (
    ("0.0", "Linear", "Constant speed from start to end"),
    ("1.0", "Smoothstep", "Ease in and ease out smoothly"),
)


class FrameshotSceneSettings(bpy.types.PropertyGroup):
    target_collection: PointerProperty(
        name="Collection",
        description="Target collection to frame and track",
        type=bpy.types.Collection,
    )
    mode: EnumProperty(
        name="Mode",
        description="Camera motion preset",
        items=MODE_ITEMS,
        default="ORBIT",
    )
    lens: FloatProperty(
        name="Focal Length",
        description="Camera focal length in millimeters",
        default=50.0,
        min=1.0,
        max=500.0,
        unit="CAMERA",
    )
    padding: FloatProperty(
        name="Padding",
        description="Framing margin multiplier around the collection bounding sphere",
        default=1.35,
        min=0.5,
        max=5.0,
        soft_min=0.8,
        soft_max=3.0,
    )
    azimuth: FloatProperty(
        name="Azimuth",
        description="Starting horizontal angle around the collection (degrees)",
        default=0.0,
        min=-360.0,
        max=360.0,
    )
    elevation: FloatProperty(
        name="Elevation",
        description="Vertical camera angle above/below horizon (degrees)",
        default=20.0,
        min=-85.0,
        max=85.0,
    )
    use_scene_range: BoolProperty(
        name="Use Scene Frame Range",
        description="Default start and end frames to the active scene frame range",
        default=True,
    )
    frame_start: IntProperty(
        name="Start Frame",
        default=1,
        min=-100000,
        max=100000,
    )
    frame_end: IntProperty(
        name="End Frame",
        default=120,
        min=-100000,
        max=100000,
    )
    easing: EnumProperty(
        name="Easing",
        description="Interpolation curve for procedural drivers",
        items=EASING_ITEMS,
        default="0.0",
    )
    orbit_angle: FloatProperty(
        name="Orbit Angle",
        description="Total rotation angle in degrees (360 for a full turntable)",
        default=360.0,
        min=-1440.0,
        max=1440.0,
    )
    dolly_start: FloatProperty(
        name="Start Distance ×",
        description="Starting distance multiplier for Dolly mode",
        default=1.5,
        min=0.1,
        max=10.0,
    )
    dolly_end: FloatProperty(
        name="End Distance ×",
        description="Ending distance multiplier for Dolly mode",
        default=0.75,
        min=0.1,
        max=10.0,
    )
    pan_span: FloatProperty(
        name="Pan Span ×",
        description="Lateral sweep width as a multiplier of framing distance",
        default=1.5,
        min=0.1,
        max=10.0,
    )
    spiral_height: FloatProperty(
        name="Spiral Height",
        description="Vertical travel distance in Blender units over the spiral",
        default=2.0,
        min=-100.0,
        max=100.0,
    )
    set_active_camera: BoolProperty(
        name="Set as Active Camera",
        description="Make the newly created camera the active scene camera",
        default=True,
    )


def register() -> None:
    bpy.utils.register_class(FrameshotSceneSettings)
    bpy.types.Scene.frameshot = PointerProperty(type=FrameshotSceneSettings)


def unregister() -> None:
    del bpy.types.Scene.frameshot
    bpy.utils.unregister_class(FrameshotSceneSettings)
