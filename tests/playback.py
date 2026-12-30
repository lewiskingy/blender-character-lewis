"""Exercise the appended character in memory. Never save test poses to the library."""

from pathlib import Path
from mathutils import Quaternion, Vector
from math import radians, sin, pi
import sys

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
src = Path(sys.argv[-1]).resolve()
with bpy.data.libraries.load(str(src), link=False) as (data, target):
    assert data.collections == ["Lewis"]
    assert not data.cameras and not data.lights and not data.actions
    target.collections = ["Lewis"]
sc = bpy.context.scene
sc.collection.children.link(target.collections[0])
obj = bpy.data.objects
rig = obj["Lewis Rig"]
head = rig.pose.bones["Head"]
gaze = rig.pose.bones["Gaze"]
for i in range(13):
    t = i / 12
    head.rotation_quaternion = Quaternion((0, 1, 0), radians(-18 + 38 * t))
    head.keyframe_insert("rotation_quaternion", frame=i + 1)
    gaze.location = (0.13 - t * 0.25, 0, 0.14 * sin(pi * t))
    gaze.keyframe_insert("location", frame=i + 1)
    for key, value in [
        ("Smile", t),
        ("BrowLift", 0.92 * sin(pi * t)),
        ("Blink", max(0, 1 - abs(i - 6) / 2.0)),
        ("Glasses", 1.0),
    ]:
        rig[key] = value
        rig.keyframe_insert(f'["{key}"]', frame=i + 1)


def sample(frame):
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()

    def points(name):
        o = obj[name].evaluated_get(dg)
        return [o.matrix_world @ o.data.vertices[k].co for k in (10, 35, 50, 65, 90)]

    for suffix in [".L", ".R"]:
        key = obj["Superior lid" + suffix].data.shape_keys.key_blocks["Lid lift"]
        expected = (1 - rig["Blink"]) * min(
            1, 0.62 * rig["BrowLift"] + max(0, 3.3 * gaze.location.z)
        )
        assert abs(key.value - expected) < 1e-5
        if frame == 5:
            assert key.value > 0.8
        if frame == 7:
            assert key.value < 0.0001
    if frame == 7:
        for side in [".L", ".R"]:
            top = points("Superior lid" + side)
            lower = points("Inferior lid" + side)
            gap = max((u - v).length for u, v in zip(top, lower))
            print("Closed lid gap, mm", side, gap * 1000)
            assert gap < 0.0001
    assert not obj["Saddle"].hide_render
    return sum([points(n) for n in ("Superior lid.L", "Iris.R", "Saddle", "Neck")], [])


track = [sample(frame) for frame in range(1, 14)]
assert (track[0][10] - track[-1][10]).length > 0.03
for i in reversed(range(13)):
    assert max((a - b).length for a, b in zip(track[i], sample(i + 1))) < 0.00001
print("Append, blink closure and reverse playback checks passed")
