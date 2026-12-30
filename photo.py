import sys, os, bpy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from math import sin, cos, radians
from mathutils import Vector as V
import _cycles


def aim(o, p):
    o.rotation_euler = (V(p) - o.location).to_track_quat("-Z", "Y").to_euler()


def setup(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.max_bounces = 3
    scene.render.use_persistent_data = True
    scene.cycles.use_denoising = _cycles.with_openimagedenoise
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 97
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (0.138, 0.166, 0.214)
    bpy.ops.object.camera_add()
    scene.camera = cam = bpy.context.object
    cam.name = "Portrait · 105 mm"
    cam.data.lens = 105
    target = (0, -0.044, 1.666)

    def light(pos, power, size, color):
        bpy.ops.object.light_add(type="AREA", location=pos)
        o = bpy.context.object
        o.data.color = color
        o.data.energy = power
        o.data.shape = "RECTANGLE"
        o.data.size = size
        o.data.size_y = 1.28 * size
        aim(o, target)

    light((-0.91, -1.04, 2.29), 34, 0.88, (1, 0.928, 0.845))
    light((1.17, -1.10, 1.87), 9, 1.16, (0.765, 0.875, 1))
    light((0.53, 0.62, 2.31), 31, 0.71, (1, 0.82, 0.624))
    light((-0.36, -0.71, 1.1), 2, 0.74, (1, 0.82, 0.672))
    bpy.ops.mesh.primitive_plane_add(
        size=20, location=(0, 1.33, 1.4), rotation=(radians(90), 0, 0)
    )
    mat = bpy.data.materials.new("Slate")
    mat.diffuse_color = (0.087, 0.123, 0.16, 1)
    bpy.context.object.data.materials.append(mat)
    bpy.context.object.name = "Sweep"
    return cam


def view(scene, a=0, mode="portrait", smile=0, blink=0, brow=0, specs=False):
    cam = scene.camera
    root = bpy.data.objects["Placement"]
    root.rotation_euler.z = radians(a)
    rig = bpy.data.objects["Lewis Rig"]
    rig["Smile"] = float(smile)
    rig["Blink"] = float(blink)
    rig["BrowLift"] = float(brow)
    if "Glasses" in rig:
        rig["Glasses"] = float(specs)
    bones = rig.pose.bones
    from mathutils import Quaternion

    bones["Head"].rotation_quaternion = Quaternion(
        (0, 1, 0), radians(-a * 0.22 if abs(a) < 38 else 0)
    )
    bones["Gaze"].location.z = 0.0
    bones["Gaze"].location.x = (
        max(-0.198, min(0.198, -a * 0.012)) if abs(a) < 38 else 0.0
    )
    rig.update_tag()
    target = (0, -0.031, 1.666)
    if mode in ("above", "below"):
        angle = radians(29 if mode == "above" else -28)
        target = (0, -0.045, 1.656)
        cam.location = (0, target[1] - 1.04 * cos(angle), target[2] + 1.04 * sin(angle))
        bones["Gaze"].location.z = 0.14 if mode == "above" else -0.115
        rig.update_tag()
    elif mode == "full":
        cam.location = (0, -6.02, 1.22)
        target = (0, 0, 0.92)
    elif mode == "head":
        cam.location = (0, -0.904, 1.696)
        target = (0, -0.037, 1.681)
    elif mode == "bust":
        cam.location = (0, -1.623, 1.69)
        target = (0, -0.031, 1.575)
    else:
        cam.location = (0, -1.187, 1.695)
        target = (0, -0.031, 1.629)
    if mode != "full":
        target = (0.033 * sin(radians(a)), target[1], target[2])
        cam.location.x = target[0]
    aim(cam, target)
    bpy.context.view_layer.update()


def render(scene, file, w, samples):
    scene.render.resolution_x = w
    scene.render.resolution_y = round(w * 1.25)
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.render.filepath = str(Path(file).resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    if args[0] == "build":
        import build

        build.build(None)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(Path(args[0]).resolve()), link=False) as (
            _,
            dest,
        ):
            dest.collections = ["Lewis"]
        bpy.context.scene.collection.children.link(dest.collections[0])
    scene = bpy.context.scene
    setup(scene)
    for v in args[3:]:
        if v.startswith("--"):
            continue
        name, ang, mode, *options = v.split(",")
        view(scene, float(ang), mode, *map(float, options))
        render(scene, "output/" + name + ".jpg", int(args[1]), int(args[2]))
