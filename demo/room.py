"""Small original interior, built in metres for the interaction study."""

from math import sin, cos, tau, pi
import bpy
from mathutils import Vector as V
from studio import paint, grid
from performance import MUG, TABLE


def solid(name, mat, verts, faces, smooth=False):
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    d.materials.append(mat)
    if smooth:
        d.polygons.foreach_set("use_smooth", [True] * len(faces))
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    return o


def box(name, mat, p, size, bevel=0.01):
    x, y, z = [a / 2 for a in size]
    o = solid(
        name,
        mat,
        [(i * x, j * y, k * z) for i in [-1, 1] for j in [-1, 1] for k in [-1, 1]],
        [
            (0, 1, 3, 2),
            (4, 6, 7, 5),
            (0, 4, 5, 1),
            (2, 3, 7, 6),
            (1, 5, 7, 3),
            (0, 2, 6, 4),
        ],
    )
    o.location = p
    if bevel:
        b = o.modifiers.new("Soft edges", "BEVEL")
        b.width = bevel
        b.segments = 5
        o.modifiers.new("Planar faces", "WEIGHTED_NORMAL")
    return o


def lathe(name, mat, p, rows, n=64):
    o = solid(
        name,
        mat,
        [
            (r * cos(tau * i / n), r * sin(tau * i / n), z)
            for z, r in rows
            for i in range(n)
        ],
        grid(n, len(rows), caps=True),
        True,
    )
    o.location = p
    return o


def post(name, mat, start, end, r, r2=None):
    d = V(end) - V(start)
    r2 = r2 or r
    o = lathe(
        name,
        mat,
        start,
        [(0, r * 0.94), (0.001, r), (d.length - 0.001, r2), (d.length, 0.93 * r2)],
        24,
    )
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def tube(name, mat, pts, r, closed=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = r
    data.bevel_resolution = 3
    s = data.splines.new("BEZIER")
    s.bezier_points.add(len(pts) - 1)
    s.use_cyclic_u = closed
    for pt, p in zip(s.bezier_points, pts):
        pt.co = p
        pt.handle_left_type = pt.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    data.materials.append(mat)
    return o


def ceramics(cream):
    amber = paint("Saffron glaze", (0.91, 0.288, 0.025), 0.25)
    mug = lathe(
        "Marigold • mug",
        amber,
        MUG,
        [
            (-0.071, 0.043),
            (-0.070, 0.048),
            (-0.063, 0.049),
            (-0.061, 0.052),
            (-0.045, 0.057),
            (0.060, 0.058),
            (0.080, 0.059),
            (0.083, 0.057),
            (0.083, 0.054),
            (0.08, 0.053),
            (-0.045, 0.051),
            (-0.057, 0.043),
            (-0.058, 0.038),
        ],
    )
    mug.data.materials.append(cream)
    for p in mug.data.polygons:
        if p.index >= 6 * 64:
            p.material_index = 1

    def part(o):
        o.parent = mug

    part(
        tube(
            "Pulled handle",
            amber,
            [
                (0.052, 0, 0.073),
                (0.084, 0, 0.074),
                (0.097, 0, 0.065),
                (0.097, 0, 0.022),
                (0.097, 0, -0.032),
                (0.087, 0, -0.046),
                (0.053, 0, -0.046),
            ],
            0.0078,
        )
    )
    for h in [-0.035, -0.028]:
        part(
            lathe(
                "Cream slip",
                cream,
                (0, 0, h),
                [(0, 0.0575), (0.001, 0.0577), (0.003, 0.0576)],
            )
        )
    coffee = paint("Coffee", (0.047, 0.013, 0.004), 0.15)
    part(lathe("Coffee", coffee, (0, 0, 0.065), [(0, 0.053), (0.001, 0.053)]))
    return mug


def furniture(oak, brass, cream):
    cushion = paint("Ginger • seat", (0.56, 0.149, 0.051), 0.72, 0.2, grain=55)
    walnut = paint("Walnut", (0.215, 0.071, 0.025), 0.38, grain=18)
    box("Chair • rails", walnut, (0, 0.398, 0.286), (0.492, 0.402, 0.065), 0.028)
    box("Chair • cushion", cushion, (0, 0.398, 0.340), (0.505, 0.419, 0.078), 0.038)
    # Upholstery welt and a curved fan of spindles.
    tube(
        "Piping",
        cushion,
        [
            (x, y, 0.345)
            for x, y in [
                (-0.18, 0.187),
                (0.18, 0.187),
                (0.238, 0.204),
                (0.252, 0.256),
                (0.252, 0.546),
                (0.232, 0.6),
                (-0.223, 0.6),
                (-0.252, 0.546),
                (-0.252, 0.256),
                (-0.238, 0.204),
            ]
        ],
        0.003,
        True,
    )
    for s in [-1, 1]:
        for t in [-1, 1]:
            post(
                "Splayed leg",
                walnut,
                (s * 0.233, 0.398 + t * 0.196, 0.002),
                (s * 0.19, 0.398 + t * 0.143, 0.302),
                0.016,
                0.029,
            )
            post(
                "Ferrule",
                brass,
                (s * 0.233, 0.398 + t * 0.196, 0),
                (s * 0.230, 0.398 + t * 0.192, 0.024),
                0.0175,
            )
        post(
            "Stile",
            walnut,
            (s * 0.225, 0.566, 0.29),
            (s * 0.241, 0.639, 0.955),
            0.024,
            0.02,
        )
    for i in range(-3, 4):
        post(
            "Spindle",
            oak,
            (i * 0.049, 0.595, 0.295),
            (i * 0.061, 0.674 - 0.003 * i * i, 0.912),
            0.012,
            0.011,
        )
    box(
        "Chair • crest", walnut, (0, 0.652, 0.924), (0.563, 0.065, 0.117), 0.032
    ).rotation_euler.x = -0.11
    x, y = 0.553, -0.116
    lathe(
        "Side table • tray",
        oak,
        (x, y, TABLE),
        [
            (-0.049, 0.168),
            (-0.039, 0.186),
            (-0.012, 0.192),
            (-0.003, 0.191),
            (0, 0.186),
            (0, 0.18),
        ],
    )
    lathe("Table • inlay", brass, (x, y, TABLE), [(-0.029, 0.191), (-0.024, 0.192)])
    for i in range(3):
        a = tau * i / 3 + 0.35
        post(
            "Tapered support",
            walnut,
            (x + 0.189 * cos(a), y + 0.189 * sin(a), 0.001),
            (x + 0.12 * cos(a), y + 0.12 * sin(a), TABLE - 0.036),
            0.013,
            0.028,
        )
    return ceramics(cream)


def print_art(x, brass, cream):
    y = 1.398
    box("Frame", brass, (x, y, 1.48), (1.27, 0.057, 1.07))
    box("Mat", cream, (x, y - 0.031, 1.48), (1.245, 0.008, 1.043), 0.003)
    sky = paint("Daybreak", (0.746, 0.335, 0.148))
    sun = paint("Pale gold", (1, 0.72, 0.33))
    box("Sky", sky, (x, y - 0.037, 1.48), (1.07, 0.006, 0.868), 0)
    post("Sun", sun, (x + 0.18, y - 0.041, 1.657), (x + 0.18, y - 0.043, 1.657), 0.157)
    for j, (color, heights) in enumerate(
        [
            ((0.43, 0.17, 0.104), [57, 48, 36, 54, 59, 47, 29, 37, 49]),
            ((0.167, 0.222, 0.221), [29, 42, 48, 32, 25, 29, 39, 42, 35]),
            ((0.041, 0.132, 0.16), [26, 17, 20, 27, 31, 19, 17, 24, 29]),
            ((0.015, 0.056, 0.079), [20, 13, 14, 10, 8, 11, 13, 18, 15]),
        ]
    ):
        hill = paint("Ridge", color)
        solid(
            "Ridge",
            hill,
            [
                (x - 0.535 + i * 1.07 / 8, y - 0.045 - 0.003 * j, 1.046 + z * 0.01)
                for i, h in enumerate(heights)
                for z in [0, h]
            ],
            [(i, i + 2, i + 3, i + 1) for i in range(0, 16, 2)],
        )


def room():
    oak = paint("Honey oak", (0.37, 0.148, 0.048), 0.39, grain=36)
    brass = paint("Satin brass", (0.51, 0.268, 0.064), 0.32, metal=0.69)
    cream = paint("Bone china", (0.91, 0.786, 0.574), 0.34)
    floor = paint("Parquet", (0.337, 0.163, 0.081), 0.62, grain=23)
    wall = paint("Peacock blue", (0.039, 0.132, 0.144), 0.86)
    trim = paint("Skirting", (0.021, 0.073, 0.085), 0.55)
    box("Wall", wall, (0, 1.5, 1.5), (18, 0.16, 6))
    box("Baseboard", trim, (0, 1.386, 0.082), (18, 0.076, 0.164))
    for j in range(-15, 15):
        box("Batten", wall, (0.43 * j, 1.41, 0.464), (0.044, 0.05, 0.743))
    box("Dado rail", trim, (0, 1.383, 0.834), (18, 0.08, 0.065))
    box("Rail • gold", brass, (0, 1.372, 0.864), (18, 0.082, 0.009), 0.004)
    for j in range(-20, 8):
        box("Floorboard", floor, (0, j * 0.226, -0.036), (20, 0.226, 0.052), 0.003)
    rug = paint("Woven flax", (0.475, 0.332, 0.201), 0.93, 0.1, grain=340)
    box("Carpet", rug, (-0.85, -0.038, -0.006), (4.53, 2.03, 0.011), 0.005)
    for offset in (0, 0.027, 0.082):
        for s in (-1, 1):
            box(
                "Border",
                cream,
                (-0.85, -0.038 + s * (0.953 - offset), -0.00035),
                (4.38 - 2 * offset, 0.013, 0.0004),
                0,
            )
            box(
                "Border",
                cream,
                (-0.85 + s * (2.19 - offset), -0.038, -0.00035),
                (0.013, 1.92 - 2 * offset, 0.0004),
                0,
            )
    print_art(-1.84, brass, cream)
    # Brass reading lamp with a glowing linen shade.
    linen = paint("Warm linen", (0.91, 0.669, 0.36), 0.73)
    shader = linen.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = (1, 0.55, 0.16, 1)
    shader.inputs["Emission Strength"].default_value = 1.4
    x, y = 0.959, 0.902
    lathe(
        "Lamp foot",
        brass,
        (x, y, 0),
        [(0, 0.169), (0.024, 0.167), (0.032, 0.153), (0.048, 0.043)],
    )
    post("Standard", brass, (x, y, 0.03), (x, y, 1.57), 0.014)
    lathe(
        "Shade",
        linen,
        (x, y, 1.415),
        [(0, 0.24), (0.008, 0.239), (0.311, 0.172), (0.319, 0.17)],
    )
    for z, r in [(1.415, 0.24), (1.728, 0.171)]:
        lathe("Shade trim", brass, (x, y, z), [(0, r), (0.007, r)])
    for x, y, scale in [
        (-1.004, 0.954, 1.0),
        (1.67, 0.802, 1.37),
        (-3.38, 0.637, 1.47),
    ]:
        pottery = paint("Sandstone", (0.61, 0.368, 0.194), 0.69)
        lathe(
            "Planter",
            pottery,
            (x, y, 0),
            [
                (0, 0.121),
                (0.04, 0.14),
                (0.293, 0.185),
                (0.32, 0.183),
                (0.33, 0.17),
                (0.308, 0.164),
            ],
        )
        for i in range(13):
            a = i * 2.4
            leaf = paint(
                "Leaf",
                [(0.056, 0.163, 0.066), (0.128, 0.254, 0.086), (0.036, 0.103, 0.061)][
                    i % 3
                ],
                0.55,
            )
            d = V((cos(a), sin(a), 0))
            mid = V((x, y, 0.313)) + d * 0.082
            high = V((0, 0, scale * (0.263 + 0.03 * i)))
            pts = []
            for j in range(19):
                t = j / 18
                p = mid + high * t + d * t * t * (0.365 - 0.021 * i)
                w = 0.075 * sin(t * pi) ** 0.71
                for k in [-1, 0, 1]:
                    pts.append(p + k * w * V((-d.y, d.x, 0)) + d * w * 0.31 * abs(k))
            solid("Leaf", leaf, pts, grid(3, 19, False), True)
    return furniture(oak, brass, cream)
