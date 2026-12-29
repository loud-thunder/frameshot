from __future__ import annotations

import bpy


def _add_prop_var(
    driver: bpy.types.Driver,
    name: str,
    target_obj: bpy.types.Object,
    prop_name: str,
) -> None:
    var = driver.variables.new()
    var.name = name
    var.type = "SINGLE_PROP"
    target = var.targets[0]
    target.id_type = "OBJECT"
    target.id = target_obj
    target.data_path = f'["{prop_name}"]'


def _clear_drivers(obj: bpy.types.Object, data_path: str) -> None:
    anim_data = obj.animation_data
    if not anim_data:
        return
    to_remove = [fc for fc in anim_data.drivers if fc.data_path == data_path]
    for fc in to_remove:
        anim_data.drivers.remove(fc)


def clear_rig_drivers(pivot: bpy.types.Object, camera: bpy.types.Object) -> None:
    """Remove all Frameshot-managed drivers from `pivot` and `camera`."""
    _clear_drivers(pivot, "rotation_euler")
    _clear_drivers(pivot, '["fs_progress"]')
    _clear_drivers(pivot, '["fs_t"]')
    _clear_drivers(camera, "location")


def _set_driver(
    obj: bpy.types.Object,
    data_path: str,
    index: int,
    expression: str,
    var_specs: list[tuple[str, bpy.types.Object, str]],
) -> None:
    fcurve = obj.driver_add(data_path, index) if index >= 0 else obj.driver_add(data_path)
    driver = fcurve.driver
    driver.type = "SCRIPTED"
    for var in list(driver.variables):
        driver.variables.remove(var)
    for var_name, target_obj, prop_name in var_specs:
        _add_prop_var(driver, var_name, target_obj, prop_name)
    driver.expression = expression


def apply_mode_drivers(
    pivot: bpy.types.Object,
    camera: bpy.types.Object,
    mode: str,
) -> None:
    """Attach procedural, editable drivers to `pivot` and `camera` for `mode`."""
    clear_rig_drivers(pivot, camera)
    pivot.rotation_euler = (0.0, 0.0, 0.0)
    camera.location = (0.0, 0.0, 0.0)

    pivot["fs_progress"] = 0.0
    pivot["fs_t"] = 0.0

    # 1. Normalized linear progress in [0, 1]
    _set_driver(
        pivot,
        '["fs_progress"]',
        -1,
        "min(1.0, max(0.0, (frame - fs) / max(1.0, fe - fs)))",
        [("fs", pivot, "fs_frame_start"), ("fe", pivot, "fs_frame_end")],
    )
    # 2. Eased progress in [0, 1] (0 = Linear, 1 = Smoothstep)
    _set_driver(
        pivot,
        '["fs_t"]',
        -1,
        "p + ease * (p * p * (3.0 - 2.0 * p) - p)",
        [("p", pivot, "fs_progress"), ("ease", pivot, "fs_easing")],
    )

    t_var = ("t", pivot, "fs_t")

    if mode == "ORBIT":
        _set_driver(
            pivot,
            "rotation_euler",
            2,
            "radians(az + orb * t)",
            [t_var, ("az", pivot, "fs_azimuth"), ("orb", pivot, "fs_orbit_angle")],
        )
        _set_driver(
            camera,
            "location",
            1,
            "-dist * cos(radians(el))",
            [("dist", pivot, "fs_distance"), ("el", pivot, "fs_elevation")],
        )
        _set_driver(
            camera,
            "location",
            2,
            "dist * sin(radians(el))",
            [("dist", pivot, "fs_distance"), ("el", pivot, "fs_elevation")],
        )

    elif mode == "STATIC":
        _set_driver(
            pivot,
            "rotation_euler",
            2,
            "radians(az)",
            [("az", pivot, "fs_azimuth")],
        )
        _set_driver(
            camera,
            "location",
            1,
            "-dist * cos(radians(el))",
            [("dist", pivot, "fs_distance"), ("el", pivot, "fs_elevation")],
        )
        _set_driver(
            camera,
            "location",
            2,
            "dist * sin(radians(el))",
            [("dist", pivot, "fs_distance"), ("el", pivot, "fs_elevation")],
        )

    elif mode == "DOLLY":
        _set_driver(
            pivot,
            "rotation_euler",
            2,
            "radians(az)",
            [("az", pivot, "fs_azimuth")],
        )
        _set_driver(
            camera,
            "location",
            1,
            "-dist * (d0 + (d1 - d0) * t) * cos(radians(el))",
            [
                t_var,
                ("dist", pivot, "fs_distance"),
                ("el", pivot, "fs_elevation"),
                ("d0", pivot, "fs_dolly_start"),
                ("d1", pivot, "fs_dolly_end"),
            ],
        )
        _set_driver(
            camera,
            "location",
            2,
            "dist * (d0 + (d1 - d0) * t) * sin(radians(el))",
            [
                t_var,
                ("dist", pivot, "fs_distance"),
                ("el", pivot, "fs_elevation"),
                ("d0", pivot, "fs_dolly_start"),
                ("d1", pivot, "fs_dolly_end"),
            ],
        )

    elif mode == "PAN":
        _set_driver(
            pivot,
            "rotation_euler",
            2,
            "radians(az)",
            [("az", pivot, "fs_azimuth")],
        )
        _set_driver(
            camera,
            "location",
            0,
            "dist * span * (t - 0.5)",
            [t_var, ("dist", pivot, "fs_distance"), ("span", pivot, "fs_pan_span")],
        )
        _set_driver(
            camera,
            "location",
            1,
            "-dist * cos(radians(el))",
            [("dist", pivot, "fs_distance"), ("el", pivot, "fs_elevation")],
        )
        _set_driver(
            camera,
            "location",
            2,
            "dist * sin(radians(el))",
            [("dist", pivot, "fs_distance"), ("el", pivot, "fs_elevation")],
        )

    elif mode == "SPIRAL":
        _set_driver(
            pivot,
            "rotation_euler",
            2,
            "radians(az + orb * t)",
            [t_var, ("az", pivot, "fs_azimuth"), ("orb", pivot, "fs_orbit_angle")],
        )
        _set_driver(
            camera,
            "location",
            1,
            "-dist * cos(radians(el))",
            [("dist", pivot, "fs_distance"), ("el", pivot, "fs_elevation")],
        )
        _set_driver(
            camera,
            "location",
            2,
            "dist * sin(radians(el)) + sh * (t - 0.5)",
            [
                t_var,
                ("dist", pivot, "fs_distance"),
                ("el", pivot, "fs_elevation"),
                ("sh", pivot, "fs_spiral_height"),
            ],
        )
    else:
        raise ValueError(f"Unsupported Frameshot mode: {mode}")
