"""Append and verify the character. Studio, pose and cameras stay in this file."""

import json
import sys
import time
from pathlib import Path
from math import radians, sin, cos, pi
import bpy
import _cycles
from mathutils import Vector, Quaternion


def append_checked(path):
    manifest = json.loads(Path(__file__).with_name("blender-asset.json").read_text())
    start = time.perf_counter()
    with bpy.data.libraries.load(str(path.resolve()), link=False) as (src, dst):
        assert set(src.collections) == set(manifest["exports"])
        assert not src.cameras and not src.lights and not src.actions
        dst.collections = ["Lewis"]
    group = dst.collections[0]
    scene.collection.children.link(group)
    bpy.context.view_layer.update()
    print(f"Append and evaluate {time.perf_counter()-start:.3f} s")
    objects = group.objects
    root = objects["Placement"]
    rig = objects["Lewis Rig"]
    spec = manifest["exports"]["Lewis"]
    assert all(name in objects for name in spec["anchors"])
    assert all(rig[name] == 0 for name in spec["controls"])
    assert [o for o in objects if o.parent is None] == [root]
    assert root.location.length == 0 and rig.parent == root and group.asset_data
    assert len(rig.data.bones) == 107
    textures = [img for img in bpy.data.images if img.source == "FILE"]
    assert {entry.filepath for img in textures for entry in img.packed_files} == {
        "//maps/front.png",
        "//maps/profile.png",
        "//textiles/stockinette.png",
        "//textiles/caban_disp_1k.jpg",
    }
    for img in textures:
        space = "sRGB" if img.packed_files[0].filepath.startswith("//maps/") else "Non-Color"
        assert img.packed_file and img.colorspace_settings.name == space, (img.name, img.colorspace_settings.name, space)
        assert all(f.filepath.startswith("//") for f in img.packed_files)
    assert objects["Shirt • point collar.L"] and objects["Shirt • point collar.R"]
    assert sum(o.name.endswith(" • nap") for o in objects) == 4
    assert all(item.library is None for item in bpy.data.user_map())
    for name, pos in {
        "EyeLine": (0, -0.107, 1.681),
        "Crown": (0, 0, 1.8034),
        "Grip.L": (0.2668, -0.05394, 0.7592),
        "Grip.R": (-0.2668, -0.05394, 0.7592),
    }.items():
        assert (objects[name].matrix_world.translation - Vector(pos)).length < 0.0001
    meshes = [obj for obj in objects if obj.type == "MESH"]
    assert all(obj.parent == rig and obj.modifiers[0].object == rig for obj in meshes)
    z = [v[2] for obj in meshes for v in obj.bound_box]
    assert abs(min(z)) < 0.001 and abs(max(z) - 1.8034) < 0.001
    # Transform the appended collection, then rewind the same pose.
    for t in (1, 0.5, 0):
        root.location.x = t
        root.rotation_euler.z = 0.5 * t
        for control in spec["controls"]:
            rig[control] = float(t)
        rig.update_tag()
        bpy.context.view_layer.update()
        assert (
            objects["Crown"].matrix_world.translation - Vector((t, 0, 1.8034))
        ).length < 0.0001
        for obj in meshes:
            keys = obj.data.shape_keys
            if keys:
                for k in list(keys.key_blocks)[1:]:
                    expected = t if k.name in spec["controls"] else 0
                    if k.name == "Lid lift":
                        expected = (1 - t) * 0.62 * t
                    assert abs(k.value - expected) < 0.0001, (k.name, k.value, expected)
    check_controls(objects)
    return group


def check_controls(objects):
    """Exercise the library without a performance or changes to the saved pose."""
    rig = objects["Lewis Rig"]
    bones = rig.pose.bones
    update = bpy.context.view_layer.update
    for side in [".L", ".R"]:
        assert rig.id_properties_ui("Thumb" + side).as_dict()["min"] == -0.25
        assert (
            bones["HandIK" + side].custom_shape and bones["FootIK" + side].custom_shape
        )
        for name in ["FootIK", "HandIK"]:
            rig[name + side] = 1.0
        rig["Thumb" + side] = -0.16
        rig["Index" + side] = 0.8
    rig.update_tag()
    update()
    for side in [".L", ".R"]:
        for end in ["Hand", "Foot"]:
            b = bones[end + side]
            assert (b.head - b.bone.head_local).length < 0.0001
        for digit in ["Index", "Thumb"]:
            tip = bones[digit + ".3" + side]
            assert (tip.tail - tip.bone.tail_local).length > 0.002
        still = bones["Little.3" + side]
        assert (still.tail - still.bone.tail_local).length < 0.0001

    hips = bones["Hips"]
    hips.location = hips.bone.matrix_local.to_3x3().inverted() @ Vector(
        (0, 0.12, -0.18)
    )
    bones["HandIK.L"].location = (0.03, -0.185, 0.21)
    bones["Ball.R"].rotation_quaternion = Quaternion((1, 0, 0), radians(18))
    bones["Gaze"].location = (0.12, 0, -0.1)
    update()
    assert (bones["Foot.L"].head - bones["Foot.L"].bone.head_local).length < 0.0002
    assert (bones["Toe.R"].tail - bones["Toe.R"].bone.tail_local).length < 0.0002
    assert bones["Foot.R"].head.z > 0.12
    assert (bones["Hand.L"].head - bones["HandIK.L"].head).length < 0.0002
    keys = objects["Iris.R"].data.shape_keys.key_blocks
    assert keys["Aim +X"].value > 0.59 and keys["Aim -Z"].value > 0.69
    for name in ["Hips", "HandIK.L", "Ball.R", "Gaze"]:
        bones[name].location = (0, 0, 0)
        bones[name].rotation_quaternion = (1, 0, 0, 0)
    for name in ["FootIK", "HandIK", "Thumb", "Index"]:
        for side in [".L", ".R"]:
            rig[name + side] = 0.0
    rig.update_tag()
    update()
    for name in ["Hand.L", "Toe.R", "Hips", "Gaze"]:
        assert (bones[name].head - bones[name].bone.head_local).length < 0.0001, name


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(loc, target, power, size, color):
    bpy.ops.object.light_add(type="AREA", location=loc)
    o = bpy.context.object
    aim(o, target)
    o.data.shape = "DISK"
    o.data.energy = power
    o.data.size = size
    o.data.color = color
    return o


def backdrop():
    # A seamless curved sweep, including the floor beneath the shoes.
    path = [(-2, 0), (1.0, 0)]
    for i in range(1, 33):
        a = pi * i / 64
        path.append((1 + 1.25 * sin(a), 1.25 * (1 - cos(a))))
    path.append((2.25, 8))
    data = bpy.data.meshes.new("Sweep")
    data.from_pydata(
        [(x, y, z - 0.001) for y, z in path for x in (-10, 10)],
        [],
        [(i, i + 1, i + 3, i + 2) for i in range(0, len(path) * 2 - 2, 2)],
    )
    o = bpy.data.objects.new("Sweep", data)
    scene.collection.objects.link(o)
    mat = bpy.data.materials.new("Fjord")
    mat.diffuse_color = (0.055, 0.144, 0.173, 1)
    mat.roughness = 0.94
    data.materials.append(mat)


def pose(group, angle, smile=0, blink=0, brow=0, yaw=0):
    group.objects["Placement"].rotation_euler.z = radians(angle)
    rig = group.objects["Lewis Rig"]
    rig["Smile"], rig["Blink"], rig["BrowLift"] = smile, blink, brow
    rig.pose.bones["Head"].rotation_mode = "XYZ"
    rig.pose.bones["Head"].rotation_euler.y = radians(yaw)
    rig.update_tag()
    return rig


def studio(group, mode):
    cover = mode == "cover"
    full = mode in ("body", "rear", "side", "straight", "motion", "seated") or cover
    x = 1 if cover else 0
    root = group.objects["Placement"]
    root.location.x = x
    bpy.ops.object.camera_add()
    scene.camera = cam = bpy.context.object
    cam.data.type = "ORTHO"
    scene.world = bpy.data.worlds.new("Cool studio")
    scene.world.color = (0.075, 0.103, 0.15)
    backdrop()
    if full:
        cam.data.ortho_scale = 3.65 if cover else 2.075
        cam.location = (0, -10, 1.69)
        aim(cam, (0, 0, 0.92))
        a = dict(straight=0, side=-90, rear=-163).get(mode, -18)
        pose(group, a, 0.56 if mode in ("body", "cover") else 0, yaw=9 if cover else 0)
        light((x + 0.93, -1.65, 2.93), (x, 0, 1.15), 96, 1.45, (1, 0.81, 0.67))
        light((x - 1.3, -2, 1.52), (x, 0, 1.1), 50, 2, (0.71, 0.87, 1))
        light((x - 0.65, 1, 2.37), (x, 0, 1.3), 106, 1.1, (1, 0.76, 0.54))
        light((x, -0.7, 0.45), (x, 0, 0.45), 6, 1.5, (0.76, 0.88, 1))
    if not full or cover:
        model = group
        scale = 4.45 if cover else 1
        if cover:
            # Second, independently posed copy in the foreground.
            with bpy.data.libraries.load(str(library.resolve()), link=False) as (
                src,
                dst,
            ):
                dst.collections = ["Lewis"]
            model = dst.collections[0]
            scene.collection.children.link(model)
            for obj in model.objects:
                if obj.type in {"EMPTY", "ARMATURE"}:
                    # Resolve by semantic role, even with Blender's numeric suffix.
                    if obj.parent is None:
                        big = obj
                    if obj.type == "ARMATURE":
                        rig = obj
            big.scale = (scale,) * 3
            big.location = (-0.62, -4, 2.081 - 1.818 * scale)
            big.rotation_euler.z = radians(31)
            rig["Smile"] = 0.34
            rig["BrowLift"] = 0.09
            rig.pose.bones["Head"].rotation_mode = "XYZ"
            rig.pose.bones["Head"].rotation_euler = (0.015, -0.19, 0.037)
            rig.update_tag()
            target = big.location + Vector((0, 0, 1.65 * scale))
        else:
            target = Vector((0, 0, 1.63))
            cam.data.ortho_scale = 0.438
            cam.location = (0, -3, 1.68)
            aim(cam, target)
            a = {"front": 0, "profile": -90, "back": -170}.get(mode, -26)
            pose(
                model,
                a,
                0.9 if mode == "smile" else 0,
                {"blink": 1.0, "half": 0.5}.get(mode, 0),
            )

        def portrait_light(delta, power, size, color):
            lamp = light(
                target + Vector(delta) * scale,
                target,
                power * scale**2,
                size * scale,
                color,
            )
            if cover:
                lamp.light_linking.receiver_collection = model

        portrait_light((0.82, -1.27, 0.99), 53, 0.94, (1, 0.81, 0.64))
        portrait_light((-1.23, -1.32, 0.24), 23, 1.45, (0.67, 0.83, 1))
        portrait_light((-0.68, 0.79, 0.7), 74, 0.81, (1, 0.71, 0.51))
        portrait_light((0.28, -1.25, 0.4), 4, 0.21, (1, 0.94, 0.87))
    return (1280, 720) if cover else (800, 1200) if full else (900, 900)


def render(dest, samples):
    scene.cycles.samples = samples
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.render.filepath = str(dest.resolve())
    bpy.ops.render.render(write_still=True)


def exercise(group, dest, samples):
    # Consecutive frames in a throwaway scene. No action goes into the library.
    rig = group.objects["Lewis Rig"]
    initial = group.objects["Grip.L"].matrix_world.translation.copy()
    for frame, t in enumerate([0, 0.25, 0.5, 0.75, 1], 1):
        scene.frame_set(frame)
        pose(group, -18 + 6 * t, t, 1 - abs(1 - 2 * t), t, 18 * t)
        for name, axis, degrees in [
            ("Forearm.L", "X", -56),
            ("UpperArm.L", "Y", -12),
            ("Hand.L", "X", -7),
            ("UpperArm.R", "X", 9),
            ("Forearm.R", "X", -13),
            ("Thigh.R", "X", -9),
            ("Shin.R", "X", 16),
            ("Foot.R", "X", -7),
            ("Chest", "Z", 4),
            ("Spine", "X", 2),
            ("Neck", "Z", 4),
        ]:
            b = rig.pose.bones[name]
            rest = b.bone.matrix_local.to_quaternion()
            b.rotation_quaternion = (
                rest.inverted()
                @ Quaternion(axis_vector(axis), radians(t * degrees))
                @ rest
            )
        bpy.context.view_layer.update()
        if frame == 5:
            assert (
                group.objects["Grip.L"].matrix_world.translation - initial
            ).length > 0.17
        render(dest.with_name(f"{dest.stem}-{frame:02d}.jpg"), samples)


def seated(group):
    """Deep-flexion fit check on a 422 mm block. The film owns any transitions."""
    rig = pose(group, -55, 0.38, yaw=11)

    def turn(name, degrees):
        b = rig.pose.bones[name]
        q = b.bone.matrix_local.to_quaternion()
        b.rotation_quaternion = (
            q.inverted() @ Quaternion((1, 0, 0), radians(degrees)) @ q
        )

    for side in (".L", ".R"):
        turn("Thigh" + side, -87)
        turn("Shin" + side, 87)
        turn("UpperArm" + side, -11)
        turn("Forearm" + side, -51)
    turn("Spine", 8)
    bpy.context.view_layer.update()
    foot = rig.pose.bones["Foot.L"]
    delta = foot.bone.head_local - foot.head
    hips = rig.pose.bones["Hips"]
    hips.location = hips.bone.matrix_local.to_3x3().inverted() @ delta
    bpy.context.view_layer.update()
    for side in (".L", ".R"):
        foot = rig.pose.bones["Foot" + side]
        assert (foot.head - foot.bone.head_local).length < 0.0001
        assert (foot.tail - foot.bone.tail_local).length < 0.0001
    bpy.ops.mesh.primitive_cube_add()
    seat = bpy.context.object
    seat.scale = (0.24, 0.212, 0.211)
    seat.rotation_euler = group.objects["Placement"].rotation_euler
    seat.location = seat.rotation_euler.to_matrix() @ Vector(
        (0, delta.y - 0.052, 0.211)
    )
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    edge = seat.modifiers.new("Roundover", "BEVEL")
    edge.width = 0.014
    edge.segments = 5
    oak = bpy.data.materials.new("Test block • oak")
    oak.diffuse_color = (0.32, 0.145, 0.061, 1)
    seat.data.materials.append(oak)
    scene.camera.data.ortho_scale = 1.71
    scene.camera.location = (0.13, -6, 1.26)
    aim(scene.camera, (0.13, 0, 0.68))


def axis_vector(axis):
    return tuple(int(k == axis) for k in "XYZ")


if __name__ == "__main__":
    source, dest, *options = sys.argv[sys.argv.index("--") + 1 :]
    library = Path(source)
    mode = options[0] if options else "cover"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    group = append_checked(library)
    scene.render.engine = "CYCLES"
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = _cycles.with_openimagedenoise
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.resolution_x, scene.render.resolution_y = studio(group, mode)
    scene.render.resolution_percentage = int(options[1]) if len(options) > 1 else 100
    samples = int(options[2]) if len(options) > 2 else 24
    if mode == "seated":
        seated(group)
    if mode == "motion":
        exercise(group, Path(dest), samples)
    else:
        render(Path(dest), samples)
