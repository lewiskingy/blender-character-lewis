"""Append a fresh library and author the interaction in a separate file."""

import sys
from pathlib import Path
import bpy
import _cycles
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
import preview
from performance import CONTACT, END, perform, curve
from room import room


def stage(scene):
    scene.world = bpy.data.worlds.new("Window light")
    scene.world.color = (0.153, 0.18, 0.23)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = _cycles.with_openimagedenoise
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_end = END
    preview.light((-2.9, -2.3, 3.52), (-0.72, 0, 0.9), 340, 2.6, (1, 0.81, 0.6))
    preview.light((1.9, -2.0, 2.65), (0, 0, 1.15), 153, 2.4, (0.74, 0.897, 1))
    preview.light((0.3, 1.29, 2.64), (-0.35, -0.1, 1.17), 174, 1.56, (1, 0.64, 0.37))
    preview.light((0.94, 0.865, 1.35), (1, 1.2, 0.81), 14, 0.4, (1, 0.51, 0.223))
    for f, title in [
        (1, "01   Arrival"),
        (53, "02   Turn"),
        (95, "03   Sit"),
        (133, "04   Reach"),
        (CONTACT, "05   Grip"),
        (187, "06   Rise"),
        (229, "07   Settle"),
    ]:
        scene.timeline_markers.new(title, frame=f)
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.name = "Tea break"
    cam.data.lens = 54
    for f in range(1, END + 1):

        def c(*pts):
            return curve(f, pts)

        target = Vector(
            (
                c(
                    (1, -1.046),
                    (23, -1.035),
                    (58, -0.18),
                    (83, 0.025),
                    (125, 0.058),
                    (132, 0.058),
                    (133, 0.277),
                    (169, 0.32),
                    (186, 0.192),
                    (187, 0.125),
                    (248, 0.128),
                ),
                0.025,
                c(
                    (1, 0.935),
                    (94, 0.935),
                    (122, 0.757),
                    (132, 0.757),
                    (133, 0.98),
                    (167, 0.975),
                    (186, 0.986),
                    (187, 0.743),
                    (193, 0.743),
                    (229, 0.937),
                ),
            )
        )
        delta = Vector(
            (
                c(
                    (1, 1.22),
                    (72, 1.92),
                    (132, 2.55),
                    (133, 0.83),
                    (186, 0.646),
                    (187, 2.43),
                    (248, 1.59),
                ),
                c(
                    (1, -6.12),
                    (71, -5.51),
                    (132, -4.78),
                    (133, -2.71),
                    (186, -2.57),
                    (187, -4.72),
                    (221, -5.49),
                ),
                c(
                    (1, 0.435),
                    (93, 0.484),
                    (132, 0.539),
                    (133, 0.389),
                    (186, 0.377),
                    (187, 0.584),
                    (241, 0.492),
                ),
            )
        )
        cam.location = target + delta
        preview.aim(cam, target)
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
    return cam


def build(library, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = preview.scene = bpy.context.scene
    group = preview.append_checked(library)
    rig = group.objects["Lewis Rig"]
    rig["HandIK.L"] = rig["HandIK.R"] = rig["FootIK.L"] = rig["FootIK.R"] = 1.0
    for f in range(1, END + 1):
        perform(rig, f)
    rig.animation_data.action.name = "Lewis • Tea break"
    rig.update_tag()
    cam = stage(scene)
    mug = room()
    scene.frame_set(CONTACT)
    hand = rig.matrix_world @ rig.pose.bones["Hand.L"].matrix
    con = mug.constraints.new("CHILD_OF")
    con.name = "Lift on contact"
    con.target = rig
    con.subtarget = "Hand.L"
    con.inverse_matrix = hand.inverted()
    for f, value in [(CONTACT - 1, 0.0), (CONTACT, 1.0)]:
        con.influence = value
        con.keyframe_insert(data_path="influence", frame=f)
    for act in bpy.data.actions:
        for fc in act.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = (
                    "CONSTANT"
                    if act == mug.animation_data.action
                    or k.co.x in (132, 186)
                    and act == cam.animation_data.action
                    else "LINEAR"
                )
    scene.frame_set(1)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    scene.sync_mode = "FRAME_DROP"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.shading.color_type = "MATERIAL"
                view.overlay.show_overlays = False
                view.region_3d.view_perspective = "CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()), compress=True)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--") + 1 :]))
