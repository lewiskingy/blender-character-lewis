"""Rest-space knit and denim finishes. The cloth maps travel with the UVs."""

from math import tau
from random import Random

import bpy
import numpy as np
from mathutils import Vector

from studio import Fibres, paint, mix


def stockinette():
    """A looping pair of yarn legs per stitch, with the next course tucked under."""
    size = 768
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size
    u = 32 * x + 0.04 * np.sin(7 * tau * y) + 0.06 * np.sin(tau * (4 * x + 3 * y))
    v = (
        40 * y
        + 0.08 * np.sin(tau * (5 * x - 3 * y))
        + 0.05 * np.cos(tau * (9 * y + 6 * x))
    )
    rng = np.random.default_rng(895)
    # Adjacent columns vary in gauge and yarn shade, including across tile edges.
    row = rng.normal(0, 0.035, (40, 32))
    h = np.zeros_like(x)
    for course in [-1, 0, 1]:
        t = v % 1 - course
        shift = row[
            (np.floor(v).astype(int) + course) % 40, np.floor(u).astype(int) % 32
        ]
        for sign in (-1, 1):
            d = (
                (u % 1 - 0.5) * sign
                - 0.21
                - 0.25 * (t - 0.5)
                - 0.027 * np.sin(t * tau)
                - shift * 0.6
            )
            radius = (d / 0.247) ** 2 + ((t - 0.5) / 0.84) ** 4
            ply = 0.045 * np.sin(tau * (d * 7 + t * 2.6))
            strand = np.sqrt(np.clip(1 - radius, 0, 1)) * (0.8 + shift + ply - 0.09 * t)
            h = np.maximum(h, strand)
    h += rng.normal(0, 0.052, h.shape)
    img = bpy.data.images.new(
        "Stockinette • yarn height", width=size, height=size, alpha=False
    )
    img.colorspace_settings.name = "Non-Color"
    pixels = np.ones((size, size, 4), dtype=np.float32)
    pixels[:, :, :3] = np.clip(h[:, :, None], 0, 1)
    img.pixels.foreach_set(pixels.ravel())
    img.filepath_raw = "//textiles/stockinette.png"
    img.pack()
    img.packed_files[0].filepath = img.filepath
    return img


def fabric(name, dark, light, knit=None):
    wool = knit is not None
    mat = paint(
        name,
        mix(dark, light, 0.5),
        0.88 if wool else 0.77,
        0.20 if wool else 0.09,
        cloth=0.0013 if wool else 0.0006,
    )
    tree = mat.node_tree
    bs = tree.nodes.get("Principled BSDF")
    bs.inputs["Specular IOR Level"].default_value = 0.13 if wool else 0.21
    bs.inputs["Sheen Tint"].default_value = (
        (0.18, 0.29, 0.24, 1) if wool else (0.37, 0.47, 0.64, 1)
    )
    bs.inputs["Sheen Roughness"].default_value = 0.73

    def node(kind, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    link = tree.links.new
    uv = tree.nodes.get("Texture Coordinate").outputs["UV"]
    caban = next(n for n in tree.nodes if n.type == "TEX_IMAGE")
    caban.location = (-850, -250)
    grain = caban.outputs["Color"]
    if wool:
        loops = node("TexImage", -850, 510)
        loops.image = knit
        link(uv, loops.inputs["Vector"])
        pattern = loops.outputs["Color"]
    else:
        # Diagonal twill, with a wider wash over the thighs.
        weave = node("TexWave", -850, 510)
        weave.bands_direction = "DIAGONAL"
        weave.inputs["Scale"].default_value = 38
        weave.inputs["Distortion"].default_value = 1.1
        link(uv, weave.inputs["Vector"])
        pattern = weave.outputs["Fac"]
    relief = node("MixRGB", -480, 280)
    relief.inputs[0].default_value = 0.33 if wool else 0.72
    link(pattern, relief.inputs[1])
    link(grain, relief.inputs[2])
    bump = tree.nodes.get("Bump")
    bump.inputs["Strength"].default_value = 0.86 if wool else 0.52
    link(relief.outputs[0], bump.inputs["Height"])
    dye = node("ValToRGB", -230, 510)
    dye.color_ramp.elements[0].position = 0.20
    dye.color_ramp.elements[0].color = (*dark, 1)
    dye.color_ramp.elements[1].position = 0.84
    dye.color_ramp.elements[1].color = (*light, 1)
    link(relief.outputs[0], dye.inputs[0])
    dye_out = dye.outputs[0]
    if wool:
        # Flecks of light and dark staple across the yarn, fixed in pattern space.
        dye_noise = node("TexNoise", -460, 850)
        dye_noise.inputs["Scale"].default_value = 26
        dye_noise.inputs["Detail"].default_value = 4
        dye_noise.inputs["Roughness"].default_value = 0.76
        link(uv, dye_noise.inputs["Vector"])
        fleck = node("ValToRGB", -210, 855)
        fleck.color_ramp.elements[0].position = 0.34
        fleck.color_ramp.elements[0].color = (0.37, 0.39, 0.41, 1)
        fleck.color_ramp.elements[1].position = 0.69
        fleck.color_ramp.elements[1].color = (1.65, 1.48, 1.4, 1)
        link(dye_noise.outputs["Fac"], fleck.inputs[0])
        blend = node("MixRGB", 55, 546)
        blend.blend_type = "MULTIPLY"
        blend.inputs[0].default_value = 1
        link(dye_out, blend.inputs[1])
        link(fleck.outputs[0], blend.inputs[2])
        dye_out = blend.outputs[0]
    else:
        fade = node("VertexColor", -220, 750)
        fade.layer_name = "Wash"
        washed = node("MixRGB", 80, 555)
        washed.blend_type = "MULTIPLY"
        washed.inputs[0].default_value = 1
        link(dye_out, washed.inputs[1])
        link(fade.outputs[0], washed.inputs[2])
        dye_out = washed.outputs[0]
    bs.location.x = 330
    tree.nodes.get("Material Output").location.x = 690
    link(dye_out, bs.inputs["Base Color"])
    return mat


def nap(obj, material, weights, count):
    """Bind wisps to the fitted, smoothed garment once in the rest pose."""
    rng = Random(obj.name)
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data = evaluated.data
    tris = [t for t in data.loop_triangles if abs(t.normal.z) < 0.94]
    wisps = Fibres(3)
    for tri in rng.choices(tris, weights=[t.area for t in tris], k=count):
        a, b, c = [data.vertices[i] for i in tri.vertices]
        f, g = rng.random() ** 0.5, rng.random()
        w = (1 - f, f * (1 - g), f * g)
        p = sum((v.co * t for v, t in zip((a, b, c), w)), Vector()) * 1000
        n = sum((v.normal * t for v, t in zip((a, b, c), w)), Vector()).normalized()
        tangent = n.cross(Vector([rng.uniform(-1, 1) for i in range(3)])).normalized()
        length = rng.uniform(1.1, 4.9)
        h = rng.uniform(0.55, 2.15)
        wisps.add(
            [
                p - n * 0.28,
                p + n * h + tangent * length * 0.45,
                p + n * h * 0.71 + tangent * length,
            ],
            [0.115, 0.097, 0.014],
            mix((0.036, 0.056, 0.023), (0.21, 0.235, 0.15), rng.random() ** 2),
        )
    wisps.finish(obj.name + " • nap", material, weights)
