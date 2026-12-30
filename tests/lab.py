import bpy
from pathlib import Path
import sys, math
from mathutils import Vector as V, Quaternion
from hashlib import sha256
import numpy as np

src = Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(src), use_scripts=False)
sc = bpy.context.scene
assert sc.camera and not bpy.data.libraries
g = bpy.data.collections["Lewis"]
r = g.objects["Lewis Rig"]
assert not bpy.data.actions
b = r.pose.bones
assert len(b) == 107
print("Rig bones", len(b))
print("Camera", sc.camera.name, "lights", len(bpy.data.lights))
assert len([i for i in bpy.data.images if i.source == "FILE"]) == 4
for pic in bpy.data.images:
    if pic.source == "FILE":
        assert pic.packed_file and pic.filepath.startswith("//")
        print(pic.name, sha256(pic.packed_file.data).hexdigest())
for side in (".L", ".R"):
    r["FootIK" + side] = 1.0
    r["HandIK" + side] = 1.0
r.update_tag()
bpy.context.view_layer.update()
start = b["Hand.L"].head.copy()
ankle = b["Foot.R"].head.copy()
b["HandIK.L"].location = (0.042, -0.19, 0.247)
b["Hips"].location = b["Hips"].bone.matrix_local.to_3x3().inverted() @ V(
    (0, 0.11, -0.13)
)
b["Head"].rotation_quaternion = Quaternion((0, 1, 0), math.radians(-25))
b["Gaze"].location = (0.05, 0, -0.126)
r["Glasses"] = 1.0
r["Blink"] = 0.7
r["Smile"] = 0.55
r["Index.L"] = 0.81
r.update_tag()
bpy.context.view_layer.update()
assert not g.objects["Saddle"].hide_render
assert (b["Hand.L"].head - b["HandIK.L"].head).length < 0.0003
assert (b["Foot.R"].head - ankle).length < 0.0003
assert (b["Index.3.L"].tail - b["Index.3.L"].bone.tail_local).length > 0.1
assert (
    abs(g.objects["Iris.L"].data.shape_keys.key_blocks["Aim -Z"].value - 0.882) < 0.0001
)
assert g.objects["Saddle"].parent == r
assert (
    abs(
        g.objects["Lewis • craniofacial surface"]
        .data.shape_keys.key_blocks["Smile"]
        .value
        - 0.55
    )
    < 0.0001
)
print("Hand travel in mm", (b["Hand.L"].head - start).length * 1000)
print("Hand target error in mm", (b["Hand.L"].head - b["HandIK.L"].head).length * 1000)
print("Planted ankle drift in mm", (b["Foot.R"].head - ankle).length * 1000)
print("Scene checks passed")
