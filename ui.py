from __future__ import annotations

import bpy

from . import properties, rig


class FRAMESHOT_PT_main_panel(bpy.types.Panel):
    bl_label = "Frameshot"
    bl_idname = "FRAMESHOT_PT_main_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Frameshot"

    def draw(self, context: bpy.types.Context) -> None:
        layout = self.layout
        settings = context.scene.frameshot

        # --- Create New Rig ---
        box = layout.box()
        box.label(text="New Camera Rig", icon="OUTLINER_OB_CAMERA")
        box.prop(settings, "target_collection")
        box.prop(settings, "mode")

        col = box.column(align=True)
        col.prop(settings, "lens")
        col.prop(settings, "padding")
        col.prop(settings, "azimuth")
        col.prop(settings, "elevation")

        timing = box.column(align=True)
        timing.prop(settings, "use_scene_range")
        if not settings.use_scene_range:
            row = timing.row(align=True)
            row.prop(settings, "frame_start")
            row.prop(settings, "frame_end")
        timing.prop(settings, "easing")

        mode = settings.mode
        if mode in {"ORBIT", "SPIRAL"}:
            box.prop(settings, "orbit_angle")
        if mode == "SPIRAL":
            box.prop(settings, "spiral_height")
        if mode == "DOLLY":
            row = box.row(align=True)
            row.prop(settings, "dolly_start")
            row.prop(settings, "dolly_end")
        if mode == "PAN":
            box.prop(settings, "pan_span")

        box.prop(settings, "set_active_camera")
        row = box.row()
        row.scale_y = 1.3
        row.enabled = settings.target_collection is not None
        row.operator("frameshot.create_rig", icon="ADD")

        # --- Selected Rig Live Controls ---
        found = rig.find_rig_from_object(context.active_object)
        if found:
            pivot, cam_obj = found
            rig_mode = str(pivot.get("fs_mode", "ORBIT"))
            target_name = str(pivot.get("fs_target_collection", ""))

            sbox = layout.box()
            sbox.label(text=f"Selected Rig ({target_name or pivot.name})", icon="CON_CAMERASOLVER")

            row = sbox.row(align=True)
            op = row.operator("frameshot.set_active_camera", text="Set Active", icon="CAMERA_DATA")
            op.view_through = False
            op_view = row.operator("frameshot.set_active_camera", text="View", icon="VIEW_CAMERA")
            op_view.view_through = True
            sbox.operator("frameshot.reframe_rig", icon="FULLSCREEN_ENTER")

            # Mode switcher
            sbox.label(text=f"Mode: {rig_mode}")
            mode_row = sbox.row(align=True)
            for ident, label, _desc in properties.MODE_ITEMS:
                short = label.split(" /")[0]
                op_m = mode_row.operator(
                    "frameshot.rebuild_drivers",
                    text=short,
                    depress=(ident == rig_mode),
                )
                op_m.mode = ident

            # Live driver parameters
            pcol = sbox.column(align=True)
            pcol.prop(pivot, '["fs_distance"]', text="Distance")
            pcol.prop(pivot, '["fs_azimuth"]', text="Azimuth")
            pcol.prop(pivot, '["fs_elevation"]', text="Elevation")
            if cam_obj and cam_obj.type == "CAMERA":
                pcol.prop(cam_obj.data, "lens", text="Focal Length")

            tcol = sbox.column(align=True)
            row = tcol.row(align=True)
            row.prop(pivot, '["fs_frame_start"]', text="Start")
            row.prop(pivot, '["fs_frame_end"]', text="End")
            tcol.prop(pivot, '["fs_easing"]', text="Easing (0=Lin, 1=Smooth)")

            if rig_mode in {"ORBIT", "SPIRAL"}:
                sbox.prop(pivot, '["fs_orbit_angle"]', text="Orbit Angle")
            if rig_mode == "SPIRAL":
                sbox.prop(pivot, '["fs_spiral_height"]', text="Spiral Height")
            if rig_mode == "DOLLY":
                row = sbox.row(align=True)
                row.prop(pivot, '["fs_dolly_start"]', text="Start ×")
                row.prop(pivot, '["fs_dolly_end"]', text="End ×")
            if rig_mode == "PAN":
                sbox.prop(pivot, '["fs_pan_span"]', text="Pan Span ×")

            del_row = sbox.row()
            del_row.operator("frameshot.delete_rig", icon="TRASH")


def register() -> None:
    bpy.utils.register_class(FRAMESHOT_PT_main_panel)


def unregister() -> None:
    bpy.utils.unregister_class(FRAMESHOT_PT_main_panel)
