"""Lewis. Anatomical portrait, in two calibrated projection spaces."""

import bpy
import studio
from pathlib import Path
from math import sin, cos, tan, asin, acos, pi, tau, sqrt, exp
from functools import lru_cache
from mathutils import Vector as V
from studio import (
    mesh,
    grid,
    paint,
    morph,
    g,
    clamp,
    smooth,
    mix,
    rng,
    sides,
    line,
    oval,
    Fibres,
)
import numpy as np

# Model coordinates are millimetres. D increases toward the face.
K = 0.178


def world(x, d, r):
    return (K * 1.024 * x, -20 - 0.185 * (d - 405), 1803.4 - K * (r - 8))


def local(p):
    x, y, z = p
    return (x / (K * 1.024), 405 - (y + 20) / 0.185, 8 + (1803.4 - z) / K)


# Vertex of the vault to the underside of the chin.
# row, half width, front plane without features, rear plane
sections = [
    (48, 2, 504, 502),
    (60, 121, 632, 368),
    (90, 205, 739, 263),
    (140, 273, 818, 184),
    (212, 353, 889, 115),
    (307, 401, 936, 64),
    (398, 423, 953, 37),
    (495, 428, 952, 28),
    (570, 421, 947, 30),
    (612, 417, 936, 35),
    (667, 411, 906, 40),
    (713, 412, 890, 44),
    (780, 416, 896, 50),
    (843, 413, 904, 60),
    (905, 404, 911, 79),
    (975, 392, 912, 110),
    (1030, 381, 929, 158),
    (1070, 372, 934, 200),
    (1110, 360, 927, 243),
    (1147, 346, 925, 302),
    (1180, 317, 921, 336),
    (1220, 280, 925, 393),
    (1260, 234, 925, 452),
    (1304, 173, 914, 535),
    (1328, 137, 886, 622),
    (1344, 79, 850, 683),
    (1351, 3, 779, 773),
]


@lru_cache(maxsize=10000)
def section(z):
    for j in range(1, len(sections)):
        if z <= sections[j][0]:
            break
    a, b, c, d = [
        sections[max(0, min(len(sections) - 1, i))] for i in range(j - 2, j + 2)
    ]
    h = c[0] - b[0]
    t = clamp((z - b[0]) / h)
    return tuple(
        b[i]
        + (c[i] - b[i]) * smooth(t)
        + h
        * t
        * (1 - t)
        * ((1 - t) * (c[i] - a[i]) / (c[0] - a[0]) - t * (d[i] - b[i]) / (d[0] - b[0]))
        for i in range(1, 4)
    )


def lip_seam(x):
    return 1066 + 10 * (x / 164) ** 4 - 3 * g(abs(x) - 52, 31) - 0.023 * x


def relief(x, r):
    a = abs(x)
    # Central glabella, split by two oblique creases, and low orbital rims.
    t = r - 605 + 13 * g(a - 210, 98) + 0.012 * x
    f = 23 * g(t, 55) * g(a - 160, 152) + 7 * g(a, 68) * g(r - 609, 65)
    f -= 5 * g(r - 660, 39) * g(a - 93, 34)
    f -= 4.5 * g(a - 26 - (617 - r) * 0.26, 6) * g(r - 583, 51)
    f -= 1.5 * g(r - 465 - 3 * sin(x * 0.018), 4) * g(a, 215)
    f -= 1 * g(r - 416 - 5 * cos(x * 0.022), 5) * g(a, 199)
    # Socket, upper cheek plane, nasojugal groove, malar pad, hollow below it.
    f -= 39 * g(a - 191, 106) * g(r - 697, 57)
    f -= 13 * g(a - 275, 81) * g(r - 675, 73)
    f += 13 * g(a - 283, 51) * g(r - 701, 32)
    f -= 8 * g(a - 142, 82) * g(r - 755 - 0.26 * (a - 141), 12)
    f += 27 * g(a - 247, 116) * g(r - 821, 94) + 12 * g(a - 154, 95) * g(r - 779, 47)
    f -= 7 * g(a - 279, 96) * g(r - 985, 119)
    f += 16 * g(a - 164, 78) * g(r - 887, 84)
    # Bridge, tip, alar lobes and recessed nares. All continuous with cheeks.
    f += 37 * g(a, 57) * g(r - 739, 88) + 74 * g(a, 71) * g(r - 841, 83)
    f += 41 * g(a, 80) * g(r - 889, 50)
    f += 49 * g(a, 71) * g(r - 912, 46) + 20 * g(a, 32) * g(r - 936, 28)
    f += 51 * g(a - 89, 31) * g(r - 907, 39)
    f += 7 * g(a - 96, 22) * g(r - 928, 18)
    f -= 8 * g(a, 66) * g(r - 861, 52)
    f += 6 * g(a, 44) * g(r - 922, 26)
    f -= 15 * g(a - 60, 20) * g(r - 927 + 0.13 * (a - 60), 10)
    f -= 7 * g(a - 120 + 0.11 * (r - 900), 15) * g(r - 899, 41)
    f -= 6 * g(a - 105 - 0.76 * (r - 929), 19) * g(r - 955, 73)
    # Muzzle, philtrum, lips, corner dimples and labiomental fold.
    f += 40 * g(a, 137) * g(r - 999, 77) + 5 * g(a - 23, 11) * g(r - 989, 37)
    f -= 5 * g(a, 15) * g(r - 997, 40)
    b = r - lip_seam(x)
    w = smooth((180 - a) / 78)
    f += w * (
        (14 + 3 * g(a - 42, 23)) * g(b + 16, 20) + 15 * g(b - 21, 24) - 6 * g(b, 5)
    )
    f -= 10 * g(a - 161, 19) * g(b, 16) + 3 * g(a, 124) * g(r - 1152, 22)
    f += 7 * g(a, 141) * g(r - 1233, 96) + 19 * g(a, 153) * g(r - 1113, 56)
    return f


def depth(x, r, w, front, rear, c):
    d = 0.5 * (front + rear + (front - rear) * c)
    if c > 0:
        # Broader frontal plane than an ellipse, retreat sharply at temples.
        p = 116 * g(r - 756, 383) + 51 * g(r - 1066, 173) + 21 * g(r - 481, 202)
        p *= 1 - 0.51 * smooth((r - 1130) / 170)
        d += p * c * (1 - c * c) + relief(x, r) * smooth(c * 2.2) * smooth(
            (1346 - r) / 75
        )
    return d


def surface(a, r):
    w, fr, bk = section(r)
    x = w * sin(a)
    d = depth(x, r, w, fr, bk, cos(a))
    # A sloping soft pad under the chin blends towards the throat.
    under = smooth((r - 1134) / 200) * smooth((865 - d) / 336)
    return world(x, d, r + 42 * under)


def front(x, r):
    w, f, b = section(r)
    return depth(x, r, w, f, b, sqrt(max(0, 1 - (x / w) ** 2)))


def smile(p):
    x, d, r = local(p)
    amt = smooth((d - 683) / 125)
    corner = g(abs(x) - 166, 87) * g(r - 1050, 78) * amt
    cheek = g(abs(x) - 219, 119) * g(r - 863, 92) * amt
    return world(
        x + x * 0.089 * corner,
        d + 12 * cheek + 3 * corner,
        r - (37 + x * 0.031) * corner - 20 * cheek,
    )


def raise_brow(p):
    x, d, r = local(p)
    k = (
        smooth((d - 663) / 143)
        * g(abs(x) - 155, 203)
        * g(r - 600, 74)
        * (1 - 0.0004 * x)
    )
    # The folds curve above each raised eyebrow and dip centrally.
    side = smooth((d - 696) / 146) * smooth((397 - abs(x)) / 168)
    fold = 0
    if 308 < r < 590 and side > 0:
        arc = 41 * g(abs(x) - 239, 144) + 3 * sin(x * 0.035)
        for row, weight in ((401, 0.48), (468, 1), (517, 0.78)):
            delta = r - row + arc * weight
            fold += weight * (6 * g(delta - 12, 15) - 6.9 * g(delta, 7))
    return world(x, d + 1.7 * k + 0.66 * side * fold, r - 39 * k)


def maps():
    out = []
    for name in ["front", "profile"]:
        img = bpy.data.images.load(
            str(Path(__file__).resolve().parent / "maps" / (name + ".png"))
        )
        img.pack()
        img.filepath_raw = "//maps/" + name + ".png"
        img.packed_files[0].filepath = img.filepath
        out.append(img)
    return out


def material(name, pics, eye=False, throat=False):
    m = paint(
        name,
        (0.49, 0.237, 0.16) if not eye else (0.64, 0.58, 0.51),
        0.47 if not eye else 0.155,
    )
    tree = m.node_tree
    bs = tree.nodes.get("Principled BSDF")

    def node(k, x, y):
        n = tree.nodes.new("ShaderNode" + k)
        n.location = x, y
        return n

    link = tree.links.new

    def tex(pic, coord, y):
        uv = node("UVMap", -1360, y)
        uv.uv_map = coord
        t = node("TexImage", -1120, y)
        t.image = pic
        t.interpolation = "Cubic"
        t.extension = "EXTEND"
        link(uv.outputs[0], t.inputs[0])
        return t.outputs[0]

    color = tex(pics[0], "Face", 560)
    if not eye:
        side = tex(pics[1], "Side", 198)
        w = node("Attribute", -975, 800)
        w.attribute_name = "Temple"
        blend = node("MixRGB", -680, 480)
        link(w.outputs["Fac"], blend.inputs[0])
        if throat:
            # Below the ears the photo patch is short. Replace stretched pores
            # with isotropic mottling and fade to the side UV at the hairline.
            coords = node("TexCoord", -1910, 620)
            freckles = node("TexNoise", -1650, 620)
            freckles.inputs["Scale"].default_value = 31
            freckles.inputs["Detail"].default_value = 5
            freckles.inputs["Roughness"].default_value = 0.65
            link(coords.outputs["Generated"], freckles.inputs[0])
            patch = node("MixRGB", -1270, 860)
            patch.inputs[1].default_value = (0.416, 0.15, 0.107, 1.0)
            patch.inputs[2].default_value = (0.652, 0.343, 0.264, 1.0)
            link(freckles.outputs[0], patch.inputs[0])
            color = patch.outputs[0]
        link(color, blend.inputs[1])
        link(side, blend.inputs[2])
        color = blend.outputs[0]
        skin_tone = node("MixRGB", -412, 531)
        skin_tone.blend_type = "MULTIPLY"
        skin_tone.inputs[0].default_value = 1
        skin_tone.inputs[2].default_value = (1.02, 0.863, 0.849, 1)
        roots = node("Attribute", -951, 1091)
        roots.attribute_name = "Scalp"
        scalp = node("MixRGB", -642, 999)
        link(roots.outputs["Fac"], scalp.inputs[0])
        link(color, scalp.inputs[1])
        scalp.inputs[2].default_value = (0.47, 0.217, 0.163, 1)
        link(scalp.outputs[0], skin_tone.inputs[1])
        cavity = node("Attribute", -417, 850)
        cavity.attribute_name = "Nares"
        shade = node("MixRGB", -162, 652)
        link(cavity.outputs["Fac"], shade.inputs[0])
        link(skin_tone.outputs[0], shade.inputs[1])
        shade.inputs[2].default_value = (0.06, 0.014, 0.008, 1)
        link(shade.outputs[0], bs.inputs["Base Color"])
        bs.inputs["Subsurface Weight"].default_value = 0.165
        bs.inputs["Subsurface Scale"].default_value = 0.0017
        bs.inputs["Specular IOR Level"].default_value = 0.32
        geo = node("TexCoord", -1150, -367)
        tex = node("TexNoise", -894, -372)
        tex.inputs["Scale"].default_value = 500
        tex.inputs["Detail"].default_value = 2.3
        link(geo.outputs["Generated"], tex.inputs[0])
        # True fine-scale relief plus albedo microcontrast for pores and stubble.
        p = node("Bump", -613, -184)
        p.inputs["Distance"].default_value = 0.00011
        p.inputs["Strength"].default_value = 0.42
        link(tex.outputs[0], p.inputs["Height"])
        p2 = node("Bump", -336, -129)
        p2.inputs["Distance"].default_value = 0.00032
        p2.inputs["Strength"].default_value = 0.57
        link(p.outputs[0], p2.inputs["Normal"])
        link(color, p2.inputs["Height"])
        link(p2.outputs[0], bs.inputs["Normal"])
        rough = node("MapRange", -581, -560)
        rough.inputs[3].default_value = 0.326
        rough.inputs[4].default_value = 0.60
        link(tex.outputs[0], rough.inputs[0])
        link(rough.outputs[0], bs.inputs["Roughness"])
    else:
        tint = node("MixRGB", -540, 340)
        tint.blend_type = "MULTIPLY"
        tint.inputs[0].default_value = 1
        tint.inputs[2].default_value = (0.63, 0.74, 0.81, 1)
        link(color, tint.inputs[1])
        link(tint.outputs[0], bs.inputs["Base Color"])
        bs.inputs["IOR"].default_value = 1.376
        bs.inputs["Coat Weight"].default_value = 0.18
        bs.inputs["Coat Roughness"].default_value = 0.108
    return m


def mapped(name, mat, pts, faces, uv, alt=None, mask=None, sub=0):
    o = mesh(name, mat, pts, faces, sub=sub)
    data = o.data
    idx = np.empty(len(data.loops), np.int32)
    data.loops.foreach_get("vertex_index", idx)
    for key, values in [("Face", uv), ("Side", alt)]:
        if values is None:
            continue
        layer = data.uv_layers.new(name=key)
        coords = np.array(values, np.float32)
        coords[:, 0] /= 1086
        coords[:, 1] = 1 - coords[:, 1] / 1448
        layer.data.foreach_set("uv", coords[idx].ravel())
    if mask is not None:
        data.attributes.new("Temple", "FLOAT", "POINT").data.foreach_set(
            "value", np.asarray(mask, np.float32)
        )
    return o


def front_uv(x, r):
    # Fit left and right facial landmarks independently, allowing a small
    # lateral shift between the nose and the centre of the skull.
    shift = (22 + 10 * g(r - 882, 109) + 3 * g(r - 1058, 152)) * smooth(
        (451 - abs(x)) / 200
    )
    return (543 + x + shift, r + 3.2 * x / 195 * g(r - 688, 121))


def profile_uv(d, r):
    y = 0.945 * r + 12 + 5 * g(r - 718, 170)
    # Keep the opposing projected ear off the underlying scalp.
    u = d
    ear = 352 + 0.26 * (y - 790)
    shift = abs(d - ear)
    if shift < 243 and 512 < y < 1077:
        k = max(0, 1 - ((y - 790) / 202) ** 2) ** 0.5
        u = d + (-1 if d < ear else 1) * k * 49 * smooth((243 - shift) / 192)
    if d < 152:
        u = 51 + d * 0.64
    return max(40, u), min(1341, y)


def skull(skin):
    P = []
    uv = []
    alt = []
    masks = []
    scalp = []
    cavities = []
    n = 368
    for j in range(435):
        r = 48 + (1351 - 48) * j / 434
        for i in range(n):
            a = (i / n - 0.5) * tau
            p = surface(a, r)
            x, d, _ = local(p)
            u, v = front_uv(x, r)
            t = smooth((abs(a) - 0.76) / 0.44)
            t *= 1 - smooth((r - 1030) / 199)
            # The nape, sides and dome have separate coordinates from the face.
            t = max(t, smooth((abs(a) - 1.29) / 0.49), smooth((277 - r) / 153))
            # On the curved underside, favour side-projected beard strands
            # where the front projection folds back on itself.
            t = max(t, smooth((r - 1085) / 96) * smooth((876 - d) / 129))
            u = max(129, min(u, 963))
            # Wrap the stubble back under the jaw instead of dragging a
            # horizontal line of pixels from the front projection.
            under = smooth((r - 1095) / 104) * smooth((1.98 - abs(a)) / 0.5)
            v -= under * max(0, 919 - d) * 0.19
            v = min(v, 1333)
            P.append(p)
            uv.append((u, v))
            pu, pv = profile_uv(d, r)
            beard = smooth((r - 1100) / 95)
            alt.append((pu + beard * 29, pv - 51 * beard * g(d - 575, 189)))
            masks.append(t)
            hole = ((abs(x) - 60) / 24) ** 2 + (
                (r - 926 + 0.13 * (abs(x) - 60)) / 11
            ) ** 2
            sparse = smooth((1.05 - abs(a)) / 0.71) * smooth((264 - r) / 117)
            scalp.append(sparse * (0.58 + 0.12 * sin(18 * a + r * 0.019)))
            cavities.append(0.68 * smooth(1.15 - hole) if d > 850 else 0.0)
    o = mapped(
        "Lewis • craniofacial surface",
        skin,
        P,
        grid(n, len(P) // n, caps=True, flip=True),
        uv,
        alt,
        masks,
        1,
    )
    o.data.attributes.new("Scalp", "FLOAT", "POINT").data.foreach_set(
        "value", np.asarray(scalp, np.float32)
    )
    o.data.attributes.new("Nares", "FLOAT", "POINT").data.foreach_set(
        "value", np.asarray(cavities, np.float32)
    )
    morph(o, "Smile", map(smile, P))
    morph(o, "BrowLift", map(raise_brow, P))


def eye_depth(q, v):
    return 872 - 0.34 * q - 0.0052 * q * q - 0.00585 * v * v


def eye_point(s, q, v, dr=0):
    return world(s * (194 + q), eye_depth(q, v) + dr, 696 + v)


def gaze(o, s):
    o.shape_key_add(name="Basis")
    for axis, dis in [(0, 14), (0, -14), (2, 10), (2, -10)]:
        key = o.shape_key_add(
            name="Aim " + ("+" if dis > 0 else "-") + "XYZ"[axis], from_mix=False
        )
        for vert in key.data:
            x, d, r = local(vert.co * 1000)
            q = s * x - 194
            v = r - 696
            dr = d - eye_depth(q, v)
            if axis == 0:
                q += dis * s
            else:
                v -= dis
            vert.co = studio.xyz(eye_point(s, q, v, dr))
        drv = key.driver_add("value").driver
        var = drv.variables.new()
        var.name = "look"
        var.type = "TRANSFORMS"
        tar = var.targets[0]
        tar.id = studio.rig
        tar.bone_target = "Gaze"
        tar.transform_space = "LOCAL_SPACE"
        tar.transform_type = "LOC_" + "XYZ"[axis]
        drv.expression = (
            f"min(1,max(0,look*{(1 if dis>0 else -1)*(5 if axis==0 else 7)}))"
        )


def eyes(skin, wet, hair):
    sclera = paint("Sclera • warm", (0.53, 0.461, 0.407), 0.21, tone=True)
    margin = paint("Lid margin", (0.29, 0.107, 0.088), 0.235)
    for s, side in sides:
        pts = []
        cols = []
        for j in range(1, 33):
            for i in range(120):
                a = tau * i / 120
                q = 83 * cos(a) * j / 32
                v = 51 * sin(a) * j / 32
                pts.append(eye_point(s, q, v))
                cols.append(
                    mix(
                        (0.284, 0.245, 0.226),
                        (0.31, 0.113, 0.074),
                        smooth((abs(q) - 24) / 53) * 0.85 + 0.39 * g(v + 23, 9),
                    )
                )
        mesh(
            "Bulbar conjunctiva" + side,
            sclera,
            pts,
            grid(120, 32, caps=True, flip=s > 0)[:-1],
            tone=cols,
        )
        pts = []
        uv = []
        for j in range(1, 30):
            for i in range(128):
                a = tau * i / 128
                t = j / 29
                q = 32.5 * t * cos(a) - 2.5
                v = 32 * t * sin(a) - 1
                pts.append(eye_point(s, q, v, 1 + 5.3 * (1 - t * t)))
                uv.append(
                    (
                        (761 if s == 1 else 370) + s * 34 * cos(a) * t,
                        (700 if s == 1 else 693) + 34 * sin(a) * t,
                    )
                )
        o = mapped(
            "Iris" + side, wet, pts, grid(128, 29, caps=True, flip=s > 0)[:-1], uv
        )
        gaze(o, s)

        for top in [True, False]:
            # Upper and lower lids slide over a curved globe, closing on one seam.
            def lid(u, t, blink):
                q = 78 * u
                fall = max(0, 1 - u * u) ** 0.78
                end = 5 + 3 * u + 2 * u * u
                open_v = (
                    end
                    + (
                        (-28 if s == 1 else -30) * (1 + 0.10 * u)
                        if top
                        else 19.6 * (1 - 0.09 * u)
                    )
                    * fall
                )
                closed = end + 9 * fall
                h = open_v + (closed - open_v) * blink
                dx = q * (1 + 0.48 * t)
                v = h + ((-85 if top else 80) - h) * t
                x = s * (194 + dx)
                r = 696 + v
                d0 = eye_depth(dx, v)
                base = front(x, r)
                depth = max(d0 + 6.8, base + 1.9)
                depth += (
                    (5.1 * g(t - 0.184, 0.124) - 5.3 * g(t - 0.403, 0.079))
                    * (1 - 0.85 * blink)
                    * fall
                    if top
                    else 4.2 * g(t - 0.21, 0.18) * fall
                )
                depth += 2.5 * g(t - 0.07, 0.046)
                depth += (base - 2.2 - depth) * max(
                    smooth((t - 0.40) / 0.55), smooth((abs(u) - 0.93) / 0.07)
                )
                uv0 = front_uv(
                    x,
                    696
                    + open_v
                    + (-6 if top else 6) * (1 - t) ** 2
                    + ((-85 if top else 80) - open_v) * t,
                )
                return world(x, depth, r), uv0

            pts = []
            uv = []
            shut = []
            for j in range(33):
                for i in range(101):
                    u = i / 50 - 1
                    p, c = lid(u, j / 32, 0)
                    pts.append(p)
                    uv.append(c)
                    shut.append(lid(u, j / 32, 1)[0])
            o = mapped(
                ("Superior lid" if top else "Inferior lid") + side,
                skin,
                pts,
                grid(101, 33, False, flip=(s < 0) == top),
                uv,
            )
            morph(o, "Blink", shut)
            if top:
                # Tie the upper lid back into the moving brow. The first
                # ring stays on the eye, also during a fully closed blink.
                lifted = []
                for i, point in enumerate(pts):
                    amount = smooth((i // 101 - 5) / 21)
                    lifted.append(mix(point, raise_brow(point), amount))
                morph(o, "BrowLift", lifted)
            for closed in [False, True]:
                path = [lid(i / 50 - 1, 0.006, int(closed))[0] for i in range(101)]
                if not closed:
                    obj = line(
                        ("Tarsal rim" if top else "Tear meniscus") + side,
                        margin,
                        path,
                        [0.09 + 0.17 * sin(pi * i / 100) for i in range(101)],
                    )
                else:
                    f = Fibres(10)
                    f.add(path, [0.09 + 0.17 * sin(pi * i / 100) for i in range(101)])
                    morph(obj, "Blink", f.pts)
            lash, down = Fibres(4), Fibres(4)
            for _ in range(100 if top else 58):
                u = rng.uniform(-0.79, 0.96)
                h = rng.uniform(2.6, 6) if top else rng.uniform(1.1, 2.4)
                c = mix((0.08, 0.039, 0.025), (0.47, 0.30, 0.185), rng.random())
                for blink, f in [(0, lash), (1, down)]:
                    p = V(lid(u, 0.042, blink)[0])
                    f.add(
                        [
                            p
                            + V(
                                (
                                    s * (u + 0.42) * t * 2.5,
                                    -h * t,
                                    (
                                        (
                                            h * 0.66 * t * t
                                            - h * (0.25 + blink * 0.81) * t
                                        )
                                        if top
                                        else -h * 0.9 * t
                                    ),
                                )
                            )
                            for t in [0, 0.19, 0.48, 0.75, 1]
                        ],
                        [0.038, 0.046, 0.044, 0.033, 0.004],
                        c,
                    )
            o = lash.finish(("Lashes" if top else "Lower lashes") + side, hair)
            morph(o, "Blink", down.pts)


def ears(skin):
    for s, side in sides:
        P = []
        uv = []
        # Contour of helix, lobule and tragus in side projection space.
        rings = [
            (0.07, -9),
            (0.56, -8),
            (0.95, -5),
            (1, 0),
            (0.976, 3),
            (0.906, 4.2),
            (0.834, 4.1),
            (0.776, 2.7),
            (0.71, 0),
            (0.575, 1.8),
            (0.488, 1.45),
            (0.42, -1.2),
            (0.26, -4),
            (0.07, -4),
        ]
        for r, k in rings:
            for i in range(96):
                a = i * tau / 96
                v = 790 + 161 * r * sin(a)
                u = 352 + 99 * r * cos(a) + 36 * r * sin(a) - 6 * r * cos(2 * a)
                xx = 74 + 0.064 * (390 - u) + k + 0.003 * (790 - v)
                x, d, z = local(world(0, u, (v - 12) / 0.945))
                P.append(world(s * xx / K, u, (v - 12) / 0.945))
                uv.append((u, v))
        o = mapped(
            "Auricle" + side,
            skin,
            P,
            grid(96, len(rings), caps=True, flip=s < 0),
            uv,
            uv,
            [1.0] * len(P),
            sub=1,
        )


def mouth(skin):
    crease = paint("Labial fissure", (0.068, 0.013, 0.016), 0.47)
    path = []
    rad = []
    for i in range(151):
        x = (i / 75 - 1) * 163
        r = lip_seam(x)
        path.append(world(x, front(x, r) + 1.1, r))
        rad.append(0.035 + 0.29 * max(0, 1 - (x / 163) ** 2) ** 0.45)
    o = line("Lip seam", crease, path, rad)
    morph(o, "Smile", (smile(v.co * 1000) for v in o.data.vertices))


def portrait():
    pics = maps()
    skin = material("Skin • dual projection", pics)
    wet = material("Cornea • limbal ring", pics, True)
    hair = paint("Filaments", (0.3, 0.18, 0.1), 0.43, 0.27, tone=True)
    skull(skin)
    eyes(skin, wet, hair)
    match_lids()
    expressive_lids()
    mouth(skin)
    ears(skin)
    neckline(material("Skin • throat", pics, throat=True))
    import spectacles, groom

    spectacles.glasses()
    groom.coat(hair)


def neckline(skin):
    if "Neck" not in studio.group.objects:
        return
    bpy.data.objects.remove(studio.group.objects["Neck"], do_unlink=True)
    pts = []
    uv = []
    alt = []
    masks = []
    for j in range(90):
        z = 1449 + 235 * j / 89
        t = smooth((z - 1523) / 109)
        for i in range(152):
            a = (i / 152 - 0.5) * tau
            u = abs(a)
            back = max(-cos(a), 0)
            throat = 5.7 * g(u, 0.24) * g(z - 1563, 17)
            chord = 5 * g(u - 0.47 - 0.006 * (z - 1510), 0.168) * g(z - 1570, 74)
            slope = 24 * g(z - 1470, 33) * sin(a) ** 2
            rx = 54 + 8 * t + 7 * g(z - 1500, 32) + slope + chord + 3 * g(z - 1550, 32)
            ry = (
                52
                + 11 * t
                + 5 * g(z - 1510, 54)
                + chord
                + throat
                + back * 5 * g(z - 1611, 70)
            )
            # Submental pad blends the underside of the jaw into the throat.
            pad = smooth((z - 1534) / 51) * g(z - 1580, 51)
            ry += 18 * pad * g(u, 0.91)
            rx += 4.4 * pad
            x = rx * sin(a)
            # Nape narrows under the occiput. Two slight transverse compression lines.
            ry -= 0.86 * g(z - 1546 - 7 * cos(a), 1.7) + 0.65 * g(
                z - 1558 - 8 * cos(a), 1.9
            )
            y = -2 - 15 * t - ry * cos(a) - 17 * back**2 * smooth((z - 1573) / 76)
            pts.append((x, y, z))
            uv.append((545 + x * 4.2, 1386 - 47 * (z - 1566) / 120))
            # Use the continuous patch of the neck to cover the throat. No chin pixels.
            arc = u if u < pi / 2 else pi - u
            xmap = 355 + 175 * (1 - 1.17 * arc)
            band = 1368 - (z - 1550) * 1.15
            nape = smooth((z - 1579) / 50) * smooth((u - 1.42) / 0.43)
            hair_u = max(75, 405 - (y + 20) / 0.185)
            hair_v = 12 + 0.945 * (8 + (1803.4 - z) / K)
            alt.append(
                (xmap * (1 - nape) + hair_u * nape, band * (1 - nape) + hair_v * nape)
            )
            masks.append(0.155 + 0.845 * nape)
    o = mapped("Neck", skin, pts, grid(152, 90, caps=True), uv, alt, masks)
    o.vertex_groups.clear()
    for i in range(90):
        z = 1449 + 235 * i / 89
        h = smooth((z - 1560) / 87)
        n = smooth((z - 1495) / 101)
        for b, w in [("Chest", 1 - n), ("Neck", n - h), ("Head", h)]:
            if w > 0:
                vg = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
                vg.add(range(i * 152, i * 152 + 152), w, "REPLACE")


def match_lids():
    """Share the fully closed rim despite shallow, asymmetric eyelid folds."""
    for suffix in (".L", ".R"):

        def blink(name):
            return (
                bpy.data.objects[name + suffix].data.shape_keys.key_blocks["Blink"].data
            )

        upper = blink("Superior lid")
        lower = blink("Inferior lid")
        for i in range(101):
            offset = (upper[i].co - lower[i].co) * 0.5
            for j, weight in enumerate((1.0, 0.70, 0.24)):
                upper[i + 101 * j].co -= weight * offset
                lower[i + 101 * j].co += weight * offset


def expressive_lids():
    """Follow an upward gaze and lift the lid with the brow until blinking."""
    for suffix in (".L", ".R"):
        for part in ("Superior lid", "Tarsal rim", "Lashes"):
            ob = bpy.data.objects[part + suffix]
            key = ob.shape_key_add(name="Lid lift", from_mix=False)
            for vert in key.data:
                x, d, r = local(vert.co * 1000)
                q = abs(x) - 194
                v = r - 696
                delta = 16.3 * max(0, 1 - (q / 78) ** 2) ** 0.78 * smooth((v + 77) / 36)
                dd = eye_depth(q, v - delta) - eye_depth(q, v)
                vert.co = studio.xyz(world(x, d + dd, r - delta))
            driver = key.driver_add("value").driver
            for prop in ("BrowLift", "Blink"):
                var = driver.variables.new()
                var.name = prop
                var.type = "SINGLE_PROP"
                var.targets[0].id = studio.rig
                var.targets[0].data_path = f'["{prop}"]'
            var = driver.variables.new()
            var.name = "look"
            var.type = "TRANSFORMS"
            target = var.targets[0]
            target.id = studio.rig
            target.bone_target = "Gaze"
            target.transform_space = "LOCAL_SPACE"
            target.transform_type = "LOC_Z"
            driver.expression = "(1-Blink)*min(1,0.62*BrowLift+max(0,3.3*look))"
