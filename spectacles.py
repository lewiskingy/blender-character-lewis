"""Fine rectangular frames and plano lenses. Visibility follows the pose."""

import studio, bpy
from studio import mesh, paint, line, sides, oval, grid
from math import tau, sin, cos, copysign


def glasses():
    rig = studio.rig
    initial = set(studio.group.objects)
    frame = paint("Graphite • enamel", (0.014, 0.009, 0.008), 0.285, metal=0.58)
    hinge = paint("Brushed gunmetal", (0.11, 0.082, 0.052), 0.28, metal=0.89)
    pad = paint("Silicone", (0.165, 0.14, 0.11), 0.386)
    m = paint("Plano • anti-reflection", (0.77, 0.85, 0.87), 0.2)
    tree = m.node_tree

    def node(k, x, y):
        t = tree.nodes.new("ShaderNode" + k)
        t.location = x, y
        return t

    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.005, 0.008, 0.018, 1)
    bs.inputs["Roughness"].default_value = 0.052
    bs.inputs["Metallic"].default_value = 0.26
    tr = node("BsdfTransparent", -100, 540)
    tr.inputs[0].default_value = (0.981, 0.993, 0.999, 1)
    blend = node("MixShader", 310, 346)
    blend.inputs[0].default_value = 0.18
    tree.links.new(tr.outputs[0], blend.inputs[1])
    tree.links.new(bs.outputs[0], blend.inputs[2])
    tree.links.new(blend.outputs[0], tree.nodes["Material Output"].inputs[0])
    for s, side in sides:

        def point(a, r=1):
            u, v = [copysign(abs(k) ** 0.51, k) * r for k in (cos(a), sin(a))]
            x = 36.55 + 29.92 * u - 1.33 * v
            z = 1676.7 + 18.05 * v + 0.34 * u + 0.58 * r * r
            y = -123.7 + 4.23 * u + 0.065 * (z - 1677) + 2.31 * r * r
            return s * x, y, z

        lens = [point(i * tau / 112, j / 16) for j in range(1, 17) for i in range(112)]
        obj = mesh(
            "Optical glass" + side, m, lens, grid(112, 16, caps=True, flip=s == 1)[:-1]
        )
        obj.visible_shadow = False
        line(
            "Rectangular rim" + side,
            frame,
            [point(i * tau / 128) for i in range(130)],
            [
                0.732 + 0.171 * sin(i * tau / 128) + 0.088 * cos(i * tau / 128)
                for i in range(130)
            ],
        )
        tube = [
            (64, -118, 1686),
            (67, -117.7, 1686),
            (69, -116.7, 1686),
            (69.8, -114.55, 1685.9),
            (70, -111.5, 1685.6),
            (70, -107, 1685.5),
            (71, -97, 1685.4),
            (74, -72, 1685.2),
            (76, -51, 1685),
            (77, -29, 1684.5),
            (78, -17, 1684.1),
            (77, -10, 1682),
            (73, -4, 1675),
            (72, 1, 1661),
        ]
        line(
            "Temple" + side,
            frame,
            [(s * x, y, z) for x, y, z in tube],
            [
                1.04,
                1.1,
                1.2,
                1.2,
                1.36,
                1.56,
                1.43,
                1.2,
                1.35,
                1.67,
                1.83,
                2.12,
                2.42,
                1.54,
            ],
        )
        oval(
            "Rivet" + side, hinge, (s * 70.8, -112.5, 1685.8), (0.63, 1.46, 0.87), n=12
        )
        line(
            "Armature pad" + side,
            hinge,
            [
                (s * x, y, z)
                for x, y, z in [
                    (7, -126.8, 1680),
                    (8, -125.9, 1680),
                    (9, -122.1, 1677),
                    (9, -119.6, 1673),
                ]
            ],
            0.49,
        )
        oval(
            "Nose pad" + side,
            pad,
            (s * 9.2, -118.4, 1673),
            (1.81, 3.71, 5.5),
            n=20,
            tilt=s * 0.34,
        )
    line(
        "Saddle",
        frame,
        [
            (
                10.0 * i / 12,
                -125.5 - 2.15 * (1 - (i / 12) ** 2),
                1689.3 - 0.93 * (i / 12) ** 2,
            )
            for i in range(-12, 13)
        ],
        1.25,
    )
    rig["Glasses"] = 0.0
    rig.id_properties_ui("Glasses").update(
        min=0.0, max=1.0, default=0.0, description="Show glasses above 0.5"
    )
    for o in set(studio.group.objects) - initial:
        for k in ("hide_render", "hide_viewport"):
            d = o.driver_add(k).driver
            v = d.variables.new()
            v.type = "SINGLE_PROP"
            v.name = "on"
            v.targets[0].id = rig
            v.targets[0].data_path = '["Glasses"]'
            d.expression = "on < 0.5"
