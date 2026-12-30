import bpy
from pathlib import Path
import sys
from mathutils import Vector as V, Quaternion
from math import radians
from hashlib import sha256
import numpy as np

src = Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(src), use_scripts=False)
s = bpy.context.scene
rig = bpy.data.objects["Lewis Rig"]
bones = rig.pose.bones
o = bpy.data.objects
print("Library", src.name, len(o), len(bones), len(bpy.data.actions))
assert len(bones) == 107 and not bpy.data.libraries
for image in bpy.data.images:
    if image.source == "FILE":
        assert image.packed_file and image.filepath.startswith("//")
        print(
            "Image",
            image.name,
            image.filepath,
            sha256(image.packed_file.data).hexdigest()[:10],
        )
print(
    "Anchors",
    *[
        o[key].matrix_world.translation
        for key in ["Grip.L", "Grip.R", "EyeLine", "Crown"]
    ]
)
print(
    "Visible extents",
    min(
        (min(v[2] for v in ob.bound_box), ob.name)
        for ob in o
        if ob.type == "MESH" and ob.parent == rig
    ),
    max(
        (max(v[2] for v in ob.bound_box), ob.name)
        for ob in o
        if ob.type == "MESH" and ob.parent == rig
    ),
)
print("Vertices", sum(len(ob.data.vertices) for ob in o if ob.type == "MESH"))


def update():
    rig.update_tag()
    bpy.context.view_layer.update()


for i in (0.0, 1.0, 0.0):
    rig["Smile"] = rig["Blink"] = rig["BrowLift"] = rig["Glasses"] = i
    rig["HandIK.L"] = rig["HandIK.R"] = rig["FootIK.L"] = rig["FootIK.R"] = i
    bones["Head"].rotation_quaternion = Quaternion((0, 1, 0), radians(27 * i))
    bones["Gaze"].location = (i * 0.16, 0, -i * 0.12)
    rig["Middle.R"] = i
    update()
    print("Pose", i, "EyeLine", o["EyeLine"].matrix_world.translation)
    print(
        "Eyes / blink / frames",
        o["Iris.L"].data.shape_keys.key_blocks["Aim +X"].value,
        o["Superior lid.L"].data.shape_keys.key_blocks["Blink"].value,
        o["Saddle"].hide_render,
    )
    assert abs(o["Iris.L"].data.shape_keys.key_blocks["Aim +X"].value - 0.8 * i) < 1e-4
    assert abs(o["Superior lid.L"].data.shape_keys.key_blocks["Blink"].value - i) < 1e-4
    assert o["Saddle"].hide_render == (i == 0.0)
    for key in ["Foot.L", "Foot.R", "Hand.L", "Hand.R"]:
        b = bones[key]
        print(key, round((b.head - b.bone.head_local).length * 1000, 4))
        assert (b.head - b.bone.head_local).length < 0.0005
for ob in o:
    if ob.type == "MESH" and ob.parent == rig:
        assert not ob.data.validate(verbose=True), ob.name
        assert all(
            abs(sum(g.weight for g in vert.groups) - 1) < 0.001
            for vert in ob.data.vertices
        ), ob.name
assert not any(
    d
    for ob in [rig, *o, *bpy.data.shape_keys]
    if ob.animation_data
    for d in ob.animation_data.drivers
    if not d.driver.is_valid
)
print("Rig, weights and meshes OK")
