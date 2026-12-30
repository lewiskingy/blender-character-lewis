"""Tapered mesh fibres anchored to the fitted head."""

import studio
from studio import Fibres, rng, mix, smooth, g, line, morph, sides
from mathutils import Vector as V
from math import tau, pi, sin, cos, sqrt
from portrait import world, local, surface, front, smile, raise_brow
from random import Random
import bpy


def coat(hair):
    hair.node_tree.nodes["Principled BSDF"].inputs["Anisotropic"].default_value = 0.34
    rand = Random(43021)
    R = rand.uniform

    def start(a):
        u = abs(a)
        return (
            178
            + 33 * sin(4 * a)
            - 56 * g(u - 0.58, 0.32)
            + 157 * smooth((u - 0.51) / 0.66)
            + 363 * smooth((u - 0.97) / 0.45)
            - 42 * g(u - 1.66, 0.19)
            + 301 * smooth((u - 1.76) / 0.73)
            + 9 * sin(a * 13)
            + 6 * cos(a * 27)
        )

    scalp = Fibres(3)
    for i in range(16800):
        a = R(-pi, pi)
        if i < 6300:
            a = R(-1.69, 1.69)
        u = abs(a)
        r = R(48, start(a) + R(-38, 29))
        if 1.52 < u < 2.09 and r > 660:
            continue
        top = 1 - smooth((r - 125) / 248)
        if r < 55 and rand.random() < 0.75:
            continue
        if u < 1.14 and rand.random() < (0.87 if r > 83 else 0.70):
            continue
        p = V(surface(a, r))
        tx = (V(surface(a + 0.0005, r)) - p).normalized()
        dr = (V(surface(a, r + 0.05)) - p).normalized()
        normal = dr.cross(tx).normalized()
        lng = R(4, 11) * (1 + 1.45 * top)
        # Growth follows the anatomical temple, with a loose diagonal sweep on top.
        axis = V((0.55 * top, 1 - 0.48 * top, 1.01 * top - 0.31)) + V(
            (R(-0.43, 0.43), R(-0.23, 0.23), R(-0.45, 0.39))
        )
        if u < 1.17 and r < 202:
            axis.y = -0.67 + R(-0.51, 0.18)
            axis.z = R(-0.34, 0.5)
        axis = (axis - normal * axis.dot(normal)).normalized()
        tangent = normal.cross(axis)
        bend = R(-3.55, 4.55)
        phase = R(0, tau)
        lift = R(0.4, 1.57) + 0.63 * top
        if rand.random() < 0.033:
            lift *= 1.79
        path = []
        for j in range(7):
            t = j / 6
            wave = sin(phase + t * 6) - sin(phase)
            x = lng * (t - 0.17 * t**3)
            h = (
                lift * (0.35 + 1.31 * top) * sin(pi * t * 0.85)
                + t * lift * (1.56 + 1.71 * top)
                - x * x * 0.005
                - 0.11
            )
            pnt = (
                p
                + axis * x
                + normal * (h + wave * 0.39 * t)
                + tangent * (bend * t * t + wave * 1.12)
            )
            path.append(pnt)
        w = R(0.032, 0.069) * (1 + 0.23 * top)
        lamp = rand.random()
        c = mix((0.071, 0.037, 0.023), (0.298, 0.204, 0.138), lamp)
        if rand.random() < 0.23 + 0.51 * (1 - top):
            c = mix((0.19, 0.164, 0.138), (0.65, 0.61, 0.56), rand.random())
        scalp.add(path, [k * w for k in (1, 0.97, 0.92, 0.88, 0.79, 0.55, 0.045)], c)
    # Wispy, irregular longer strands at the thinning forelock.
    for i in range(81):
        # Clusters meet in a soft, off-centre broken point at the brow.
        a0 = R(-0.83, 0.74)
        r0 = R(78, 164) - 35 * abs(a0)
        end = 252 + 68 * g(a0 - 0.19, 0.31) - 84 * abs(a0) + R(-56, 44)
        twist = R(-0.26, 0.24)
        phase = R(0, tau)
        height = R(3.2, 10.5)
        for _ in range(rand.randint(3, 11)):
            a = a0 + R(-0.048, 0.048)
            r = max(67, r0 + R(-25, 20))
            reach = max(70, end - r + R(-25, 23))
            bend = twist + R(-0.071, 0.071)
            h = height + R(-2.2, 2.4)
            w = R(0.036, 0.072)
            wave = phase + R(-0.75, 0.75)
            path = []
            for j in range(12):
                t = j / 11
                arc = a + bend * t + 0.079 * sin(wave + 7.6 * t) * t
                row = r + reach * (0.82 * t + 0.18 * t * t)
                p = V(surface(arc, row))
                dr = V(surface(arc, row + 0.3)) - p
                dx = V(surface(arc + 0.002, row)) - p
                n = dr.cross(dx).normalized()
                lift = -0.15 + h * (
                    sin(2.76 * t) + 0.29 * t + 0.12 * sin(wave + 7 * t) * t
                )
                path.append(p + n * lift)
            color = mix(
                (0.053, 0.028, 0.018), (0.44, 0.335, 0.228), rand.random() ** 1.24
            )
            scalp.add(path, [w * (1 - 0.96 * (j / 11) ** 4) for j in range(12)], color)
    peak = max(p.z for p in scalp.pts)
    for p in scalp.pts:
        if p.z > 1787:
            p.z = 1787 + (p.z - 1787) * 16.4 / (peak - 1787)
    scalp.finish("Groom • ash and silver", hair)
    stubble = Fibres(3)
    for i in range(46300):
        r = R(732, 1347)
        spread = 1.53 + 1.36 * smooth((r - 1060) / 208)
        a = R(-spread, spread)
        x = abs(local(surface(a, r))[0])
        lip = 918 + 49 * g(x, 38) + 0.003 * x * x
        tash = smooth((r - lip) / 55) * smooth((1059 - r) / 31) * smooth((200 - x) / 60)
        chin = smooth((r - 1104 - 14 * g(x, 74)) / 50)
        cheek = smooth((x - 113) / 101) * smooth(
            (r - 1111 + 0.00126 * x * x + 20 * sin(0.028 * x)) / 72
        )
        burn = smooth((abs(a) - 1.04) / 0.26) * smooth((r - 754) / 146)
        if rand.random() > max(tash, chin, cheek, burn) * smooth(
            (spread - abs(a)) / 0.41
        ):
            continue
        if abs(r - 1067) < 29 and x < 160:
            continue
        p = V(surface(a, r))
        u = (V(surface(a + 0.001, r)) - p).normalized()
        v = (V(surface(a, r + 0.25)) - p).normalized()
        n = v.cross(u).normalized()
        side = 1 if a > 0 else -1
        vec = (
            v + u * (side * (0.59 if tash > 0.25 else -0.3) + R(-0.44, 0.39))
        ).normalized()
        l = R(1.85, 4.4) * (1 + 0.14 * tash)
        # Let short hair follow the curved underside of the jaw.
        if r > 1140:
            vec = (
                vec + 0.47 * smooth((r - 1140) / 120) * V((0, 1, -0.34))
            ).normalized()
        c = mix((0.159, 0.082, 0.041), (0.89, 0.80, 0.67), rand.random() ** 0.75)
        if rand.random() < 0.34:
            c = mix(c, (0.69, 0.647, 0.573), 0.74)
        w = R(0.038, 0.076)
        stubble.add(
            [
                p - n * 0.14,
                p + n * R(0.26, 0.68) + vec * 0.44 * l,
                p + n * R(0.65, 1.92) + vec * l,
            ],
            [w * 0.86, w, 0.006],
            c,
        )
    obj = stubble.finish("Groom • pale stubble", hair)
    morph(obj, "Smile", map(smile, stubble.pts))
    for s, name in sides:
        brow = Fibres(3)
        for i in range(345):
            t = R(0, 1)
            x = 98 + 222 * t
            r = 624 - 23 * sin(pi * t) + R(-15, 16) + s * 1.6
            pts = []
            l = R(26, 72)
            for j in range(5):
                a = j / 4
                u = s * (x + l * a)
                v = r - 8 * sin(pi * a) + a * (33 * t - 22)
                pts.append(world(u, front(u, v) + 9 * sin(pi * a) + 4 * a - 0.57, v))
            w = R(0.021, 0.048)
            c = mix((0.235, 0.123, 0.048), (0.755, 0.596, 0.38), rand.random())
            brow.add(pts, [0.025, w, w, 0.027, 0.003], c)
        obj = brow.finish("Groom • fair brow" + name, hair)
        morph(obj, "BrowLift", map(raise_brow, brow.pts))
