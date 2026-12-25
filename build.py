"""Build the Northlight library. All modelling coordinates are in metres."""

import math
from pathlib import Path
import sys
import bpy


def finish(name, mat, bevel=0):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft edge", "BEVEL")
        mod.width, mod.segments = bevel, 3
    return obj


def lathe(name, mat, low, high, radius, top=None, xy=(0, 0), edge=0.025):
    bpy.ops.mesh.primitive_cone_add(
        vertices=96,
        radius1=radius,
        radius2=radius if top is None else top,
        depth=high - low,
        location=(*xy, (low + high) / 2),
    )
    return finish(name, mat, edge)


def rail(mat, radius, z, width=0.035):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96,
        minor_segments=12,
        major_radius=radius,
        minor_radius=width,
        location=(0, 0, z),
    )
    finish("Ring", mat)


def panel(name, mat, width, depth, height, y, z, angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(y * math.sin(angle), -y * math.cos(angle), z))
    obj = bpy.context.object
    obj.scale = (width, depth, height)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = angle
    return finish(name, mat, 0.035)


def paint(name, colour, metallic=0, glow=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.37
    shader.inputs["Emission Color"].default_value = (*colour, 1)
    shader.inputs["Emission Strength"].default_value = glow
    return mat


def build(dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cream = paint("Limewash", (0.86, 0.79, 0.62))
    red = paint("Signal red", (0.62, 0.032, 0.012), 0.15)
    dark = paint("Gunmetal", (0.025, 0.048, 0.071), 0.62)
    stone = paint("Slate", (0.11, 0.15, 0.19))
    brass = paint("Brass", (0.86, 0.47, 0.12), 0.77)
    lamp = paint("Amber lens", (1, 0.42, 0.065), glow=4)
    glass = paint("Window", (0.023, 0.11, 0.14), 0.23)
    lathe("Foundation", stone, 0, 0.40, 3.25)
    lathe("Plinth", dark, 0.40, 0.65, 2.89)
    lathe("Skirt", stone, 0.65, 1.02, 2.67, 2.48)

    def radius(z):
        return 2.55 - 0.084 * z

    for a, b, mat in [
        (1, 4, cream),
        (4, 6.1, red),
        (6.1, 8.5, cream),
        (8.5, 10.6, red),
        (10.6, 11.2, cream),
    ]:
        lathe("Tower", mat, a, b, radius(a), radius(b), edge=0.005)
    for z, r in [(0.44, 3.03), (1, 2.46), (11.18, 1.72)]:
        rail(dark, r, z, 0.064)
    panel("Portal", stone, 1.38, 0.49, 2.52, 2.29, 2.24)
    panel("Door", red, 1.08, 0.16, 2.3, 2.49, 2.13)
    for i in range(4):
        panel("Step", stone, 1.7, 0.43, 0.26 * (i + 1), 3.89 - i * 0.38, 0.13 * (i + 1))
    for angle, z in [(0, 5.08), (0, 7.31), (0, 9.52), (1.57, 3.02), (1.57, 7.31), (1.57, 9.52)]:
        r = radius(z)
        panel("Sill", dark, 0.75, 0.28, 1.24, r, z, angle)
        panel("Pane", glass, 0.56, 0.08, 1.04, r + 0.13, z, angle)
        panel("Mullion", brass, 0.58, 0.04, 0.045, r + 0.18, z, angle)
    lathe("Corbel", cream, 11.2, 11.83, 1.63, 2.52)
    lathe("Gallery", dark, 11.83, 12, 2.6)
    for z in (12.3, 12.62, 12.94):
        rail(dark, 2.48, z)
    for i in range(24):
        a = math.tau * i / 24
        lathe("Guard", dark, 12, 12.97, 0.036, xy=(2.48 * math.cos(a), 2.48 * math.sin(a)), edge=0)
        if i % 2 == 0:
            lathe(
                "Lantern frame",
                dark,
                12.45,
                14.24,
                0.055,
                xy=(1.32 * math.cos(a), 1.32 * math.sin(a)),
            )
    lathe("Lantern base", red, 12, 12.47, 1.44)
    lathe("Lens", lamp, 12.47, 14.16, 0.89)
    for i in range(12):
        rail(brass, 0.91, 12.59 + i * 0.13, 0.028)
    lathe("Eaves", dark, 14.18, 14.38, 1.64)
    lathe("Roof", red, 14.38, 15.46, 1.69, 0.19)
    lathe("Finial", brass, 15.46, 16, 0.085, 0.03)

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 13.35))
    bpy.context.object.name = "LensAnchor"
    bpy.ops.object.empty_add(type="PLAIN_AXES")
    root = bpy.context.object
    root.name = "Foot"
    group = bpy.data.collections.new("Northlight")
    for obj in list(bpy.context.scene.objects):
        if obj != root:
            obj.parent = root
        group.objects.link(obj)
    group.asset_mark()
    bpy.data.libraries.write(str(dest), {group}, fake_user=True, compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
