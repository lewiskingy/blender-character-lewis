"""Build the standalone character in Blender 4.3 or its Python module."""

import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio
import controls
import form
from studio import link, xyz, sides
from portrait import portrait
from tailoring import dress


def skeleton():
    root = link(bpy.data.objects.new("Placement", None))
    root.empty_display_size = 0.16
    data = bpy.data.armatures.new("Lewis skeleton")
    rig = link(bpy.data.objects.new("Lewis Rig", data))
    rig.parent = root
    rig.show_in_front = False
    data.display_type = "STICK"
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, parent, head, tail):
        b = data.edit_bones.new(name)
        b.head = form.posepoint(head, name)
        b.tail = form.posepoint(tail, name)
        if parent:
            b.parent = data.edit_bones[parent]

    bone("Hips", None, (0, 0, 864), (0, 0, 990))
    bone("Spine", "Hips", (0, 0, 990), (0, 0, 1160))
    bone("Chest", "Spine", (0, 0, 1160), (0, 0, 1370))
    bone("Neck", "Chest", (0, 0, 1370), (0, 0, 1490))
    bone("Head", "Neck", (0, 0, 1490), (0, 0, 1740))
    for s, side in sides:
        bone("UpperArm" + side, "Chest", (204 * s, 0, 1319), (278 * s, -5, 1050))
        bone(
            "Forearm" + side,
            "UpperArm" + side,
            (278 * s, -5, 1050),
            (306 * s, -41, 837),
        )
        bone("Hand" + side, "Forearm" + side, (306 * s, -41, 837), (307 * s, -62, 704))
        bone("Thigh" + side, "Hips", (100 * s, 0, 865), (118 * s, -20, 493))
        bone("Shin" + side, "Thigh" + side, (118 * s, -20, 493), (134 * s, 0, 99))
        bone("Foot" + side, "Shin" + side, (134 * s, 0, 99), (145 * s, -147, 37))
    hidden = controls.extend(data, bone)
    bpy.ops.object.mode_set(mode="OBJECT")
    controls.setup(rig, hidden)
    for name in ["Smile", "Blink", "BrowLift"]:
        rig[name] = 0.0
        rig.id_properties_ui(name).update(min=0.0, max=1.0, default=0.0)

    def anchor(name, bone, p):
        obj = link(bpy.data.objects.new(name, None))
        obj.empty_display_size = 0.025
        obj.parent = rig
        obj.parent_type = "BONE"
        obj.parent_bone = bone
        obj.location = data.bones[bone].matrix_local.to_3x3().inverted() @ (
            form.posepoint(p, name) - data.bones[bone].tail_local
        )

    anchor("EyeLine", "Head", (0, -150, 1612))
    anchor("Crown", "Head", (0, 0, 1803))
    for s, side in sides:
        anchor("Grip" + side, "Hand" + side, (s * 290, -62, 757))
    return rig


def build(dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    studio.rng.seed(71190)
    group = studio.group = bpy.data.collections.new("Lewis")
    bpy.context.scene.collection.children.link(group)
    studio.rig = skeleton()
    if not "--head" in sys.argv:
        dress()
        controls.correctives()
        form.wardrobe()
    portrait()
    group.asset_mark()
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.shading.color_type = "MATERIAL"
                view.overlay.show_overlays = False
                view.region_3d.view_location = (0, 0, 0.92)
                view.region_3d.view_distance = 3.18
                view.region_3d.view_rotation = xyz((0.24, -1, 0.07)).to_track_quat(
                    "Z", "Y"
                )
    if dest:
        bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
