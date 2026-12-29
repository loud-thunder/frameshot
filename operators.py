from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty

from . import drivers, properties, rig


class FRAMESHOT_OT_create_rig(bpy.types.Operator):
    bl_idname = "frameshot.create_rig"
    bl_label = "Create Camera Rig"
    bl_description = "Create an Empty pivot and tracked Camera rig around the selected collection"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context: bpy.types.Context):
        settings = context.scene.frameshot
        col = settings.target_collection
        if col is None:
            self.report({"WARNING"}, "Select a target collection first")
            return {"CANCELLED"}

        pivot, cam_obj = rig.create_camera_rig(context, col, settings)

        for obj in context.selected_objects:
            obj.select_set(False)
        pivot.select_set(True)
        context.view_layer.objects.active = pivot
        context.view_layer.update()

        self.report({"INFO"}, f"Created {settings.mode.title()} rig '{cam_obj.name}' for '{col.name}'")
        return {"FINISHED"}


class FRAMESHOT_OT_reframe_rig(bpy.types.Operator):
    bl_idname = "frameshot.reframe_rig"
    bl_label = "Re-frame Collection"
    bl_description = "Recalculate collection bounds and update pivot center and distance"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context: bpy.types.Context):
        found = rig.find_rig_from_object(context.active_object)
        if not found:
            self.report({"WARNING"}, "Select a Frameshot rig first")
            return {"CANCELLED"}
        pivot, _ = found
        if not rig.reframe_rig(pivot):
            self.report({"WARNING"}, "Target collection no longer exists")
            return {"CANCELLED"}
        context.view_layer.update()
        self.report({"INFO"}, f"Re-framed '{pivot.name}'")
        return {"FINISHED"}


class FRAMESHOT_OT_rebuild_drivers(bpy.types.Operator):
    bl_idname = "frameshot.rebuild_drivers"
    bl_label = "Switch / Rebuild Mode Drivers"
    bl_description = "Rebuild procedural drivers on the selected rig for the chosen mode"
    bl_options = {"REGISTER", "UNDO"}

    mode: EnumProperty(
        name="Mode",
        items=properties.MODE_ITEMS,
        default="ORBIT",
    )

    def execute(self, context: bpy.types.Context):
        found = rig.find_rig_from_object(context.active_object)
        if not found or not found[1]:
            self.report({"WARNING"}, "Select a Frameshot rig with a child camera")
            return {"CANCELLED"}
        pivot, cam_obj = found
        pivot["fs_mode"] = self.mode
        drivers.apply_mode_drivers(pivot, cam_obj, self.mode)
        pivot.update_tag()
        cam_obj.update_tag()
        context.view_layer.update()
        self.report({"INFO"}, f"Rebuilt drivers for {self.mode}")
        return {"FINISHED"}


class FRAMESHOT_OT_set_active_camera(bpy.types.Operator):
    bl_idname = "frameshot.set_active_camera"
    bl_label = "Set Active Camera"
    bl_description = "Set this rig's camera as the active scene camera"
    bl_options = {"REGISTER", "UNDO"}

    view_through: BoolProperty(
        name="View Through Camera",
        default=False,
    )

    def execute(self, context: bpy.types.Context):
        found = rig.find_rig_from_object(context.active_object)
        if not found or not found[1]:
            self.report({"WARNING"}, "Select a Frameshot rig with a child camera")
            return {"CANCELLED"}
        _, cam_obj = found
        context.scene.camera = cam_obj
        if self.view_through and context.space_data and context.space_data.type == "VIEW_3D":
            context.space_data.region_3d.view_perspective = "CAMERA"
        return {"FINISHED"}


class FRAMESHOT_OT_delete_rig(bpy.types.Operator):
    bl_idname = "frameshot.delete_rig"
    bl_label = "Delete Rig"
    bl_description = "Delete the selected Frameshot rig (Pivot Empty and Camera)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context: bpy.types.Context):
        found = rig.find_rig_from_object(context.active_object)
        if not found:
            self.report({"WARNING"}, "Select a Frameshot rig first")
            return {"CANCELLED"}
        pivot, cam_obj = found
        if cam_obj is not None:
            cam_data = cam_obj.data
            bpy.data.objects.remove(cam_obj, do_unlink=True)
            if cam_data and cam_data.users == 0:
                bpy.data.cameras.remove(cam_data)
        bpy.data.objects.remove(pivot, do_unlink=True)
        return {"FINISHED"}


_CLASSES = (
    FRAMESHOT_OT_create_rig,
    FRAMESHOT_OT_reframe_rig,
    FRAMESHOT_OT_rebuild_drivers,
    FRAMESHOT_OT_set_active_camera,
    FRAMESHOT_OT_delete_rig,
)


def register() -> None:
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister() -> None:
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
