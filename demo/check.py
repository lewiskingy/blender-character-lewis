"""Inspect the saved performance in a fresh Blender process, including backwards seeks."""

from pathlib import Path
import sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from performance import CONTACT, END, MUG, STRIDES, TABLE
from studio import sides


def check(src):
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve()), use_scripts=False)
    scene = bpy.context.scene
    rig = bpy.data.objects["Lewis Rig"]
    b = rig.pose.bones
    mug = bpy.data.objects["Marigold • mug"]
    # Contact tests only need the rig, anchors and contact surfaces. Skip
    # evaluating dense portrait hair on every frame of this temporary load.
    for obj in bpy.data.collections["Lewis"].objects:
        if obj.name.startswith(("Groom •", "Lewis • craniofacial", "Jumper •")):
            obj.hide_viewport = True
    deps = bpy.context.evaluated_depsgraph_get()
    assert scene.frame_end == END and scene.render.fps == 24
    assert not bpy.data.libraries and all(
        i.packed_file for i in bpy.data.images if i.source == "FILE"
    )
    assert len(rig.data.bones) == 107 and b["Gaze"].custom_shape
    assert all(
        b[part + side].custom_shape
        for s, side in sides
        for part in ["HandIK", "FootIK", "Knee", "Elbow", "Heel", "Tip", "Ball"]
    )

    def coords(name):
        o = bpy.data.objects[name].evaluated_get(deps)
        buf = np.empty(len(o.data.vertices) * 3, dtype=np.float32)
        o.data.vertices.foreach_get("co", buf)
        return buf.reshape((-1, 3))

    def surface(name):
        obj = bpy.data.objects[name].evaluated_get(deps)
        mesh = obj.to_mesh()
        try:
            return BVHTree.FromPolygons(
                [obj.matrix_world @ v.co for v in mesh.vertices],
                [p.vertices[:] for p in mesh.polygons],
            )
        finally:
            obj.to_mesh_clear()

    def check_grip():
        bar = surface("Pulled handle")
        for name in ["Thumb", "Finger 1", "Finger 2", "Finger 3", "Finger 4"]:

            def signed_distance(v):
                closest, normal, _, dist = bar.find_nearest(v)
                return dist if (v - closest).dot(normal) > 0 else -dist

            gap = min(signed_distance(Vector(v)) for v in coords(name + ".L"))
            print(name, "handle clearance in mm", round(gap * 1000, 2))
            assert -0.0015 < gap < 0.0015, (name, gap)

    def relative():
        return (rig.matrix_world @ b["Hand.L"].matrix).inverted() @ mug.matrix_world

    def snapshot():
        return np.array(
            [
                *mug.matrix_world,
                *b["Hand.L"].matrix,
                *b["Foot.R"].matrix,
                *b["Head"].matrix,
            ]
        )

    poses = {}
    prev = {}
    peak = {}
    mins = {}

    def measure(label, v, f):
        if label not in mins or v < mins[label][0]:
            mins[label] = (round(float(v), 6), f)
        if label not in peak or v > peak[label][0]:
            peak[label] = (round(float(v), 6), f)

    for f in range(1, END + 1):
        scene.frame_set(f)
        poses[f] = snapshot()
        for s, side in sides:
            for part in ["Foot", "Hand"]:
                err = (b[part + side].head - b["MCH." + part + side].head).length
                measure("IK", err, f)
            for part in ["Thigh", "Shin", "Foot", "Hand", "Forearm", "UpperArm"]:
                k = part + side
                rot = b[k].matrix.to_quaternion()
                if k in prev:
                    rot.make_compatible(prev[k])
                    measure(part, rot.rotation_difference(prev[k]).angle, f)
                prev[k] = rot
            outsole = coords("Outsole" + side)
            low = outsole[:, 2].min()
            measure("sole", low, f)
            if not any(a < f < z for a, z, *_ in STRIDES[s]):
                measure("plant", abs(low), f)
            # Wait for the final three-frame heel roll to finish.
            flat = STRIDES[s][-1][1] + 3
            if f >= flat:
                if f == flat:
                    prev[side] = outsole
                measure("slide", abs(outsole - prev[side]).max(), f)
        if 53 <= f <= 90:
            for name in ["Foxing", "Oxford"]:
                assert not surface(name + ".L").overlap(surface(name + ".R")), (f, name)
        if 123 <= f <= 195:
            jeans = np.vstack(
                [coords("Jeans • straight cut" + side) for _, side in sides]
            )
            x, y, z = jeans.T
            gap = z[(abs(x) < 0.23) & (y > 0.216) & (y < 0.577)].min() - 0.379
            measure("seat", gap, f)
        if 72 <= f < CONTACT:
            hand = np.vstack(
                [
                    coords(name + ".L")
                    for name in [
                        "Finger 1",
                        "Finger 2",
                        "Finger 3",
                        "Finger 4",
                        "Palm",
                        "Thumb",
                        "Shirt • cuff",
                    ]
                ]
            )
            x, y, z = (hand - np.asarray(MUG)).T
            clearance = np.maximum(
                np.hypot(x, y) - 0.059, np.maximum(z - 0.083, -0.071 - z)
            )
            measure("cup", clearance.min(), f)
        if f <= CONTACT:
            measure("transfer", (mug.matrix_world.translation - MUG).length, f)
        if f == CONTACT:
            bind = np.array(relative())
            check_grip()
            assert rig["Index.L"] > 0.78 and rig["Thumb.L"] < 0
            assert (
                bpy.data.objects["Iris.L"].data.shape_keys.key_blocks["Aim +X"].value
                > 0.3
            )
            assert (
                bpy.data.objects["Jeans • straight cut.L"]
                .data.shape_keys.key_blocks["Seat.L"]
                .value
                > 0.55
            )
        if f >= CONTACT:
            measure("carry", abs(np.array(relative()) - bind).max(), f)
            measure("height", mug.matrix_world.translation.z - TABLE - 0.071, f)
            measure(
                "level",
                (
                    mug.matrix_world.to_3x3() @ Vector((0, 0, 1)) - Vector((0, 0, 1))
                ).length,
                f,
            )
        for name in ["Crown", "Marigold • mug"]:
            pos = bpy.data.objects[name].matrix_world.translation
            pt = world_to_camera_view(scene, scene.camera, pos)
            measure(name, min(pt.x, pt.y, 1 - pt.x, 1 - pt.y), f)
    for f in [END, CONTACT, CONTACT - 1, 110, 1, 58, 178, 202, 45, 1]:
        scene.frame_set(f)
        assert np.allclose(snapshot(), poses[f], atol=0.00005), f
    print("Minimum (value, frame)", mins)
    print("Maximum (value, frame)", peak)
    assert all(
        peak[k][0] < 0.25
        for k in ["Thigh", "Shin", "Foot", "Hand", "Forearm", "UpperArm"]
    )
    assert peak["IK"][0] < 0.0005
    assert mins["sole"][0] > -0.002 and peak["plant"][0] < 0.002
    assert peak["slide"][0] < 0.0004
    assert mins["seat"][0] > -0.014 and peak["seat"][0] < 0.009
    assert mins["cup"][0] > 0
    assert peak["transfer"][0] < 0.0001 and peak["carry"][0] < 0.0001
    assert peak["level"][0] < 0.0002 and peak["height"][0] > 0.33
    assert mins["Crown"][0] > 0.01 and mins["Marigold • mug"][0] > 0.02
    print("Tea break passed all", END, "frames")


if __name__ == "__main__":
    check(Path(sys.argv[-1]))
